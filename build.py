#!/usr/bin/env python3
"""Compile ``features/*`` into AdGuard filter lists.

Each feature lives in ``features/<id>/`` and contains

* ``feature.toml``  metadata and default params (required)
* ``rules.txt``     raw AdGuard rules, ``{{param}}`` placeholders allowed (optional)
* ``script.js``     JS injected as a ``#%#`` rule, reads params from ``__CONFIG__`` (optional)

Outputs

* ``dist/features/<id>.txt``  one standalone list per feature, built with default params
* ``dist/youtube-fixes.txt``  combined list of features enabled in ``config.toml``,
                              built with the params overridden there

Usage
    python build.py            # build
    python build.py --check    # fail if dist/ is out of date (CI)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
FEATURES_DIR = ROOT / "features"
CONFIG_FILE = ROOT / "config.toml"
DIST_DIR = ROOT / "dist"
COMBINED_NAME = "youtube-fixes.txt"

HOMEPAGE = "https://github.com/lucasvhol/adguard-youtube-fixes"
LIST_TITLE = "YouTube Fixes"
PLACEHOLDER_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")
ESBUILD_VERSION = "0.24.2"


class BuildError(Exception):
    """Raised for any invalid feature or config."""


@dataclass(frozen=True, slots=True)
class Feature:
    id: str
    name: str
    description: str
    trusted: bool
    default_enabled: bool
    domain: str
    requires: tuple[str, ...] = ()
    params: dict[str, Any] = field(default_factory=dict)
    rules_path: Path | None = None
    script_path: Path | None = None

    @classmethod
    def load(cls, directory: Path) -> Feature:
        manifest = directory / "feature.toml"
        if not manifest.is_file():
            raise BuildError(f"{directory.name}: missing feature.toml")
        meta = tomllib.loads(manifest.read_text(encoding="utf-8"))

        rules = directory / "rules.txt"
        script = directory / "script.js"
        if not rules.is_file() and not script.is_file():
            raise BuildError(f"{directory.name}: needs rules.txt and/or script.js")

        try:
            return cls(
                id=directory.name,
                name=meta["name"],
                description=meta["description"],
                trusted=bool(meta.get("trusted", False)),
                default_enabled=bool(meta.get("default_enabled", True)),
                domain=meta.get("domain", "www.youtube.com"),
                requires=tuple(meta.get("requires", ())),
                params=dict(meta.get("params", {})),
                rules_path=rules if rules.is_file() else None,
                script_path=script if script.is_file() else None,
            )
        except KeyError as exc:
            raise BuildError(f"{directory.name}: feature.toml missing key {exc}") from exc

    def render(self, overrides: dict[str, Any] | None = None) -> list[str]:
        params = self._merge_params(overrides or {})
        lines: list[str] = []
        if self.rules_path:
            lines.extend(self._render_rules(params))
        if self.script_path:
            lines.append(f"{self.domain}#%#{minify_js(self.script_path, params)}")
        return lines

    def _merge_params(self, overrides: dict[str, Any]) -> dict[str, Any]:
        unknown = overrides.keys() - self.params.keys()
        if unknown:
            raise BuildError(f"{self.id}: unknown params in config.toml {sorted(unknown)}")
        merged = {**self.params, **overrides}
        for key, default in self.params.items():
            if type(merged[key]) is not type(default):
                raise BuildError(
                    f"{self.id}: param {key!r} must be {type(default).__name__}, "
                    f"got {type(merged[key]).__name__}"
                )
        return merged

    def _render_rules(self, params: dict[str, Any]) -> list[str]:
        def substitute(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in params:
                raise BuildError(f"{self.id}: rules.txt uses undefined param {key!r}")
            return str(params[key])

        assert self.rules_path is not None
        out: list[str] = []
        for raw in self.rules_path.read_text(encoding="utf-8").splitlines():
            line = raw.rstrip()
            if line:
                out.append(PLACEHOLDER_RE.sub(substitute, line))
        return out


def minify_js(path: Path, params: dict[str, Any]) -> str:
    """Minify a script into a single line, injecting params as ``__CONFIG__``."""
    npx = shutil.which("npx")
    if npx is None:
        raise BuildError("npx not found; Node.js is required to build script.js features")
    cmd = [
        npx, "--yes", f"esbuild@{ESBUILD_VERSION}", str(path),
        "--minify", "--format=iife", "--target=es2020", "--charset=utf8",
        f"--define:__CONFIG__={json.dumps(params, separators=(',', ':'))}",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise BuildError(f"esbuild failed for {path}:\n{proc.stderr}")
    code = proc.stdout.strip()
    if "\n" in code:
        raise BuildError(f"{path}: minified output spans multiple lines (template literal?)")
    return code


def header(
    title: str,
    description: str,
    body: list[str],
    trusted: bool,
    requires: tuple[str, ...] = (),
) -> list[str]:
    digest = hashlib.sha256("\n".join(body).encode()).hexdigest()[:12]
    lines = [
        f"! Title: {title}",
        f"! Description: {description}",
        f"! Homepage: {HOMEPAGE}",
        "! Expires: 1 day",
        f"! Build: {digest}",
    ]
    if trusted:
        lines.append("! Requires: install as TRUSTED (contains JS or trusted scriptlets)")
    if requires:
        lines.append(f"! Requires features: {', '.join(requires)} (subscribe to those lists too)")
    lines.append("! Generated by build.py, edit features/ instead")
    return lines


def load_features() -> dict[str, Feature]:
    dirs = sorted(p for p in FEATURES_DIR.iterdir() if p.is_dir())
    features = {d.name: Feature.load(d) for d in dirs}
    for fid, feature in features.items():
        unknown = [dep for dep in feature.requires if dep not in features]
        if unknown:
            raise BuildError(f"{fid}: requires unknown features {unknown}")
    return features


def load_config(features: dict[str, Feature]) -> dict[str, dict[str, Any]]:
    """Return ``{feature_id: param_overrides}`` for enabled features, in config order."""
    raw = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8")).get("features", {})
    unknown = raw.keys() - features.keys()
    if unknown:
        raise BuildError(f"config.toml references unknown features {sorted(unknown)}")

    # Features listed in config.toml keep that order; unlisted ones follow alphabetically
    order = [*raw, *(fid for fid in features if fid not in raw)]
    enabled: dict[str, dict[str, Any]] = {}
    for fid in order:
        entry = dict(raw.get(fid, {}))
        if entry.pop("enabled", features[fid].default_enabled):
            enabled[fid] = entry

    for fid in enabled:
        missing = [dep for dep in features[fid].requires if dep not in enabled]
        if missing:
            raise BuildError(f"{fid} requires {missing} to be enabled in config.toml")
    return enabled


def build() -> dict[Path, str]:
    features = load_features()
    enabled = load_config(features)
    outputs: dict[Path, str] = {}

    for fid, feature in features.items():
        body = feature.render()
        head = header(
            f"{LIST_TITLE} / {feature.name}",
            feature.description,
            body,
            feature.trusted,
            feature.requires,
        )
        outputs[DIST_DIR / "features" / f"{fid}.txt"] = "\n".join(head + body) + "\n"

    combined: list[str] = []
    for fid, overrides in enabled.items():
        feature = features[fid]
        combined.append(f"! ---- {fid}: {feature.name}")
        combined.extend(feature.render(overrides))
    needs_trust = any(features[fid].trusted for fid in enabled)
    head = header(
        LIST_TITLE,
        f"Combined list, features: {', '.join(enabled) or 'none'}",
        combined,
        needs_trust,
    )
    outputs[DIST_DIR / COMBINED_NAME] = "\n".join(head + combined) + "\n"
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="verify dist/ is up to date")
    args = parser.parse_args()

    try:
        outputs = build()
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    expected = set(outputs)
    existing = set(DIST_DIR.rglob("*.txt")) if DIST_DIR.exists() else set()

    if args.check:
        stale = sorted(
            str(p.relative_to(ROOT))
            for p in expected
            if not p.is_file() or p.read_text(encoding="utf-8") != outputs[p]
        )
        orphans = sorted(str(p.relative_to(ROOT)) for p in existing - expected)
        if stale or orphans:
            for p in stale:
                print(f"stale: {p}", file=sys.stderr)
            for p in orphans:
                print(f"orphan: {p}", file=sys.stderr)
            print("run `python build.py` and commit dist/", file=sys.stderr)
            return 1
        print(f"dist/ up to date ({len(expected)} files)")
        return 0

    for path in existing - expected:
        path.unlink()
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"built {len(outputs)} files into {DIST_DIR.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
