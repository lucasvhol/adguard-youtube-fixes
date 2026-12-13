#!/usr/bin/env python3
"""Compile ``features/*`` into AdGuard filter lists.

Each feature lives in ``features/<id>/`` and contains

* ``feature.toml``  metadata and default params (required)
* ``rules.txt``     raw AdGuard rules, ``{{param}}`` placeholders allowed (optional)
* ``script.js``     JS injected as a ``#%#`` rule, reads params from ``__CONFIG__`` (optional)

``groups.toml`` assigns every feature to exactly one themed group and defines
presets as combinations of groups.

Outputs (all built with default params, except the custom list)

* ``dist/features/<id>.txt``  one list per feature
* ``dist/groups/<id>.txt``    one list per group, groups never overlap so they stack
* ``dist/presets/<id>.txt``   one list per preset, pick only one
* ``dist/youtube-fixes.txt``  custom list from ``config.toml`` (optional ``base`` preset
                              plus per-feature overrides and params)
* ``dist/INDEX.md``           table of every preset and group with its raw URL
* ``README.md``               tables between ``<!-- generated:* -->`` markers are rewritten

Usage
    python build.py            # build
    python build.py --check    # fail if dist/ is out of date (CI)
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote
from typing import Any

ROOT = Path(__file__).resolve().parent
FEATURES_DIR = ROOT / "features"
CONFIG_FILE = ROOT / "config.toml"
GROUPS_FILE = ROOT / "groups.toml"
DIST_DIR = ROOT / "dist"
COMBINED_NAME = "youtube-fixes.txt"
README_FILE = ROOT / "README.md"

HOMEPAGE = "https://github.com/lucasvhol/adguard-youtube-fixes"
RAW_BASE = "https://raw.githubusercontent.com/lucasvhol/adguard-youtube-fixes/main"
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


@dataclass(frozen=True, slots=True)
class Bundle:
    """A named set of features: a group (themed, disjoint) or a preset (set of groups)."""

    id: str
    name: str
    description: str
    features: tuple[str, ...]
    icon: str = ""


def check_requires(members: list[str] | tuple[str, ...], features: dict[str, Feature], where: str) -> None:
    present = set(members)
    for fid in members:
        missing = [dep for dep in features[fid].requires if dep not in present]
        if missing:
            raise BuildError(f"{where}: {fid} requires {missing}")


def _unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))


def load_bundles(features: dict[str, Feature]) -> tuple[dict[str, Bundle], dict[str, Bundle]]:
    """Load ``groups.toml``. Every feature must belong to exactly one group."""
    raw = tomllib.loads(GROUPS_FILE.read_text(encoding="utf-8"))

    groups: dict[str, Bundle] = {}
    owner: dict[str, str] = {}
    for gid, meta in raw.get("groups", {}).items():
        members = tuple(meta["features"])
        unknown = [fid for fid in members if fid not in features]
        if unknown:
            raise BuildError(f"group {gid}: unknown features {unknown}")
        for fid in members:
            if fid in owner:
                raise BuildError(f"{fid} is in both groups {owner[fid]!r} and {gid!r}")
            owner[fid] = gid
        check_requires(members, features, f"group {gid}")
        groups[gid] = Bundle(gid, meta["name"], meta["description"], members, meta.get("icon", ""))

    orphans = sorted(features.keys() - owner.keys())
    if orphans:
        raise BuildError(f"features without a group in groups.toml: {orphans}")

    presets: dict[str, Bundle] = {}
    for pid, meta in raw.get("presets", {}).items():
        group_ids = meta.get("groups", [])
        unknown = [gid for gid in group_ids if gid not in groups]
        if unknown:
            raise BuildError(f"preset {pid}: unknown groups {unknown}")
        extra = meta.get("features", [])
        exclude = set(meta.get("exclude", []))
        unknown = [fid for fid in [*extra, *exclude] if fid not in features]
        if unknown:
            raise BuildError(f"preset {pid}: unknown features {unknown}")

        members = _unique([fid for gid in group_ids for fid in groups[gid].features] + extra)
        members = [
            fid for fid in members
            if fid not in exclude and not (meta.get("exclude_trusted") and features[fid].trusted)
        ]
        check_requires(members, features, f"preset {pid}")
        presets[pid] = Bundle(pid, meta["name"], meta["description"], tuple(members), meta.get("icon", ""))
    return groups, presets


def load_config(features: dict[str, Feature], presets: dict[str, Bundle]) -> dict[str, dict[str, Any]]:
    """Return ``{feature_id: param_overrides}`` for the custom list in ``config.toml``.

    ``base = "<preset>"`` seeds the enabled set; without it each feature's
    ``default_enabled`` applies. ``[features.<id>]`` blocks override either.
    """
    doc = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    raw = doc.get("features", {})
    unknown = raw.keys() - features.keys()
    if unknown:
        raise BuildError(f"config.toml references unknown features {sorted(unknown)}")

    base = doc.get("base")
    if base is not None and base not in presets:
        raise BuildError(f"config.toml base {base!r} is not a preset in groups.toml")
    base_members = presets[base].features if base else ()

    def default(fid: str) -> bool:
        return fid in base_members if base else features[fid].default_enabled

    order = _unique([*base_members, *raw, *features])
    enabled: dict[str, dict[str, Any]] = {}
    for fid in order:
        entry = dict(raw.get(fid, {}))
        if entry.pop("enabled", default(fid)):
            enabled[fid] = entry

    check_requires(list(enabled), features, "config.toml")
    return enabled


def render_bundle(
    features: dict[str, Feature],
    title: str,
    description: str,
    selection: dict[str, dict[str, Any]],
) -> str:
    body: list[str] = []
    for fid, overrides in selection.items():
        body.append(f"! ---- {fid}: {features[fid].name}")
        body.extend(features[fid].render(overrides))
    trusted = any(features[fid].trusted for fid in selection)
    desc = f"{description} Features: {', '.join(selection) or 'none'}."
    return "\n".join(header(title, desc, body, trusted) + body) + "\n"


def raw_url(path: Path) -> str:
    return f"{RAW_BASE}/{path.relative_to(ROOT).as_posix()}"


def render_index(
    features: dict[str, Feature],
    groups: dict[str, Bundle],
    presets: dict[str, Bundle],
) -> str:
    def trust(ids: tuple[str, ...]) -> str:
        return "yes" if any(features[f].trusted for f in ids) else "no"

    out = [
        "# Subscription index",
        "",
        "Generated by build.py. Subscribe to ONE preset, or stack any number of groups,",
        "or use custom/individual lists. Mixing a preset with groups that overlap it runs rules twice.",
        "",
        "## Presets",
        "",
        "| Preset | Description | Trusted | Features | URL |",
        "|---|---|---|---|---|",
    ]
    for pid, b in presets.items():
        url = raw_url(DIST_DIR / "presets" / f"{pid}.txt")
        out.append(f"| `{pid}` | {b.description} | {trust(b.features)} | {len(b.features)} | {url} |")
    out += ["", "## Groups", "", "| Group | Description | Trusted | Features | URL |", "|---|---|---|---|---|"]
    for gid, b in groups.items():
        url = raw_url(DIST_DIR / "groups" / f"{gid}.txt")
        members = ", ".join(f"`{f}`" for f in b.features)
        out.append(f"| `{gid}` | {b.description} | {trust(b.features)} | {members} | {url} |")
    out += ["", "## Custom", "", f"Built from config.toml: {raw_url(DIST_DIR / COMBINED_NAME)}", ""]
    return "\n".join(out)


# ----------------------------------------------------------------- README

README_MARK = re.compile(
    r"(<!-- generated:(?P<name>[a-z-]+):start -->\n).*?(\n<!-- generated:(?P=name):end -->)",
    re.DOTALL,
)


def subscribe_link(path: Path, title: str) -> str:
    """One-click ``abp:subscribe``-style link that AdGuard intercepts."""
    return (
        "https://subscribe.adblockplus.org/?location="
        f"{quote(raw_url(path), safe='')}&title={quote(title, safe='')}"
    )


def _md(text: str) -> str:
    """Escape text for a Markdown table cell (HTML tags and pipes)."""
    return html.escape(text, quote=False).replace("|", "\\|")


def _yes_no(flag: bool) -> str:
    return "✅" if flag else "—"


def readme_blocks(
    features: dict[str, Feature],
    groups: dict[str, Bundle],
    presets: dict[str, Bundle],
) -> dict[str, str]:
    def trusted(ids: tuple[str, ...]) -> bool:
        return any(features[f].trusted for f in ids)

    rows = ["| | Preset | What you get | Fixes | Trusted | Install |", "|---|---|---|:---:|:---:|---|"]
    for pid, b in presets.items():
        link = subscribe_link(DIST_DIR / "presets" / f"{pid}.txt", f"{LIST_TITLE} ({b.name})")
        rows.append(
            f"| {b.icon} | **{_md(b.name)}** | {_md(b.description)} | {len(b.features)} "
            f"| {_yes_no(trusted(b.features))} | [**Subscribe**]({link}) |"
        )
    preset_table = "\n".join(rows)

    rows = ["| | Group | Fixes | Trusted | Install |", "|---|---|---|:---:|---|"]
    for gid, b in groups.items():
        link = subscribe_link(DIST_DIR / "groups" / f"{gid}.txt", f"{LIST_TITLE} ({b.name})")
        members = "<br>".join(f"`{f}`" for f in b.features)
        rows.append(f"| {b.icon} | **{_md(b.name)}**<br><sub>{_md(b.description)}</sub> | {members} "
                    f"| {_yes_no(trusted(b.features))} | [Subscribe]({link}) |")
    group_table = "\n".join(rows)

    owner = {f: g for g in groups.values() for f in g.features}
    rows = ["| | Fix | What it does | Trusted |", "|---|---|---|:---:|"]
    for g in groups.values():
        for fid in g.features:
            f = features[fid]
            extra = f"<br><sub>Needs `{'`, `'.join(f.requires)}`</sub>" if f.requires else ""
            rows.append(f"| {g.icon} | **{_md(f.name)}**<br><sub>`{fid}`</sub> | {_md(f.description)}{extra} | {_yes_no(f.trusted)} |")
    feature_table = "\n".join(rows)

    rows = ["| | Fix | Trusted | Install |", "|---|---|:---:|---|"]
    for fid, f in sorted(features.items(), key=lambda kv: (list(groups).index(owner[kv[0]].id), kv[0])):
        link = subscribe_link(DIST_DIR / "features" / f"{fid}.txt", f"{LIST_TITLE} ({f.name})")
        rows.append(f"| {owner[fid].icon} | `{fid}` | {_yes_no(f.trusted)} | [Subscribe]({link}) |")
    single_table = "\n".join(rows)

    params = ["| Fix | Param | Default |", "|---|---|---|"]
    for fid, f in features.items():
        for key, val in f.params.items():
            params.append(f"| `{fid}` | `{key}` | `{json.dumps(val)}` |")

    return {
        "presets": preset_table,
        "groups": group_table,
        "features": feature_table,
        "single": single_table,
        "params": "\n".join(params),
    }


def render_readme(blocks: dict[str, str]) -> str:
    text = README_FILE.read_text(encoding="utf-8")
    found: set[str] = set()

    def sub(match: re.Match[str]) -> str:
        name = match.group("name")
        if name not in blocks:
            raise BuildError(f"README.md has unknown generated block {name!r}")
        found.add(name)
        return f"{match.group(1)}{blocks[name]}{match.group(3)}"

    out = README_MARK.sub(sub, text)
    missing = blocks.keys() - found
    if missing:
        raise BuildError(f"README.md is missing generated blocks {sorted(missing)}")
    return out


def build() -> dict[Path, str]:
    features = load_features()
    groups, presets = load_bundles(features)
    enabled = load_config(features, presets)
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

    for kind, bundles in (("groups", groups), ("presets", presets)):
        label = kind[:-1].capitalize()
        for bid, b in bundles.items():
            outputs[DIST_DIR / kind / f"{bid}.txt"] = render_bundle(
                features, f"{LIST_TITLE} / {label} / {b.name}", b.description, {f: {} for f in b.features}
            )

    outputs[DIST_DIR / COMBINED_NAME] = render_bundle(
        features, LIST_TITLE, "Custom list built from config.toml.", enabled
    )
    outputs[DIST_DIR / "INDEX.md"] = render_index(features, groups, presets)
    outputs[README_FILE] = render_readme(readme_blocks(features, groups, presets))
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
    existing = {p for p in DIST_DIR.rglob("*") if p.is_file()} if DIST_DIR.exists() else set()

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
            print("run `python build.py` and commit dist/ and README.md", file=sys.stderr)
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
