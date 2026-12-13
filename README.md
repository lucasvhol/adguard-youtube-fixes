# adguard-youtube-fixes

AdGuard filters that turn YouTube into a calmer, subscriptions-first site. Every fix is an independent feature you can enable, disable or tune on its own.

## Subscribe

Lists come in four granularities. Pick **one** approach, because overlapping lists run the same rules twice.

| Approach | When | URL pattern |
|---|---|---|
| **Preset** | Pick a ready-made combination, subscribe to exactly one | `dist/presets/<preset>.txt` |
| **Groups** | Stack themed blocks, groups never overlap so any combination is safe | `dist/groups/<group>.txt` |
| **Custom** | Start from a preset in `config.toml`, toggle features, tune params | `dist/youtube-fixes.txt` |
| **Single features** | Full manual control, built with default params | `dist/features/<feature>.txt` |

All URLs start with `https://raw.githubusercontent.com/lucasvhol/adguard-youtube-fixes/main/`. [`dist/INDEX.md`](dist/INDEX.md) lists every preset and group with its full URL.

### Presets

| Preset | Groups | Trusted |
|---|---|---|
| `minimal` | home, privacy | yes |
| `focus` | minimal + watch-page, sidebar | yes |
| `full` | focus + feed, anti-clickbait | yes |
| `full-no-js` | full without trusted features (no redirects, hide-watched, autoplay-off) | no |
| `everything` | full + experimental | yes |

### Groups

| Group | Features |
|---|---|
| `home` | `subscriptions-home`, `guide-hide-home`, `shorts-redirect`, `hide-shorts` |
| `watch-page` | `hide-related-sidebar`, `center-watch-layout`, `hide-endscreen`, `autoplay-off` |
| `feed` | `hide-watched`, `hide-feed-mixes`, `grid-density` |
| `sidebar` | `guide-hide-explore`, `guide-hide-more-from-youtube`, `guide-hide-you-extras`, `guide-hide-footer` |
| `anti-clickbait` | `lowercase-titles`, `disable-hover-previews` |
| `privacy` | `strip-tracking-params` |
| `experimental` | `hide-feed-shelves`, `prune-related-responses`, `dearrow-titles` |

Groups and presets are defined in [`groups.toml`](groups.toml). Every feature belongs to exactly one group, and the build fails on orphans, duplicates or a preset that breaks a feature's `requires`.

### Installing

In AdGuard go to Settings → Filters → Custom → Add custom filter, paste the URL, and tick **Trusted** when the list contains JS (the header says so). Rules that need trust are silently ignored otherwise.

On the MV3 browser extension (Chrome/Edge), JS rules additionally need *Allow user scripts* turned on in the browser's extension details page for AdGuard. The desktop apps for Windows, Mac and Android don't need this.

## Features

| ID | What it does | Trusted | Default |
|---|---|---|---|
| `subscriptions-home` | Redirects `/` to the subscriptions feed | yes | on |
| `guide-hide-home` | Hides the Home entry in the sidebar | no | on |
| `shorts-redirect` | Opens `/shorts/<id>` in the regular player | yes | on |
| `hide-shorts` | Hides Shorts shelves, items and the guide entry | no | on |
| `hide-related-sidebar` | Hides the related videos column on watch pages | no | on |
| `center-watch-layout` | Collapses the empty right column and centers the watch page, needs `hide-related-sidebar` | no | on |
| `guide-hide-explore` | Hides the sidebar Explore section | no | on |
| `guide-hide-more-from-youtube` | Hides the sidebar More from YouTube section | no | on |
| `guide-hide-footer` | Hides the sidebar legal/copyright footer | no | on |
| `guide-hide-you-extras` | Hides Your videos, Your clips, Your courses | no | on |
| `hide-endscreen` | Hides end screen grid, up-next overlay, cards | no | on |
| `hide-feed-mixes` | Hides auto-generated Mix playlists | no | on |
| `hide-feed-shelves` | Removes every shelf from the subscriptions grid | no | off |
| `hide-watched` | Hides videos watched past a threshold | yes | on |
| `disable-hover-previews` | Stops hover autoplay on thumbnails | no | on |
| `lowercase-titles` | Lowercases titles to defuse ALL-CAPS clickbait | no | on |
| `grid-density` | Sets videos per row in grids | no | on |
| `strip-tracking-params` | Removes `si` and `pp` from URLs | no | on |
| `autoplay-off` | Turns the autoplay toggle off | yes | on |
| `prune-related-responses` | Strips related videos from the watch-next API response | no | off |
| `dearrow-titles` | Replaces titles with DeArrow community titles | yes | off |

`dearrow-titles` is off by default because it sends hashed video ID prefixes (4 hex chars of SHA-256, k-anonymous) to `sponsor.ajay.app`. `prune-related-responses` is off because it only affects in-app navigation and may interfere with playlist queues.

### Params

| Feature | Param | Default | Notes |
|---|---|---|---|
| `subscriptions-home` | `target` | `"/feed/subscriptions"` | Any YouTube path |
| `hide-watched` | `threshold` | `90` | Percent watched, `0` hides anything started |
| `hide-watched` | `pages` | `["/feed/subscriptions"]` | Path prefixes, e.g. add `"/@"` for channels |
| `grid-density` | `items_per_row` | `5` | |
| `dearrow-titles` | `min_votes` | `0` | Minimum votes for unlocked titles |
| `dearrow-titles` | `show_original_on_hover` | `true` | Original title as tooltip |
| `dearrow-titles` | `api` | `"https://sponsor.ajay.app"` | Self-hosted mirror if you run one |

## Customizing

Edit `config.toml` and push. The `build` workflow regenerates `dist/` and commits it. `base` picks the starting preset, feature blocks override it.

```toml
base = "focus"

[features.hide-watched]
enabled = true
threshold = 50
pages = ["/feed/subscriptions", "/@"]

[features.autoplay-off]
enabled = false
```

Unknown feature IDs, unknown params, wrongly typed params and enabled features whose `requires` are disabled all fail the build.

With the sidebar features on, the left menu keeps Subscriptions, the You section (History, Playlists, Watch later, Liked videos, Downloads), your subscribed channels and Settings.

## Layout

```
features/<id>/
├── feature.toml   # name, description, trusted, default_enabled, requires, [params]
├── rules.txt      # AdGuard rules, {{param}} placeholders allowed
└── script.js      # optional, compiled into one #%# rule, params via __CONFIG__
groups.toml        # groups (disjoint) and presets (combinations of groups)
config.toml        # custom list, base preset plus overrides and params
build.py           # compiles features/ into dist/
dist/              # generated, do not edit by hand
```

### Adding a feature

1. Create `features/<new-id>/feature.toml` with at least `name` and `description`.
2. Add `rules.txt`, `script.js`, or both.
3. Add it to exactly one group in `groups.toml`.
4. Optionally add a `[features.<new-id>]` block to `config.toml`.
5. Run `python build.py` (Python 3.11+, Node.js for `script.js` features).

Scripts are minified with esbuild into a single line. Read params from the `__CONFIG__` global, which esbuild replaces with the feature's params at build time. YouTube enforces Trusted Types, so build DOM with `textContent` / `createElement`, never `innerHTML`.

## Local build

```sh
python build.py          # regenerate dist/
python build.py --check  # exit 1 if dist/ is stale (used on PRs)
```

## Maintenance notes

YouTube renames renderer components a few times a year (the progress bar and title lockups currently exist in two variants each). When a rule stops matching, check the element in DevTools and update the matching `rules.txt` or selector list in `script.js`. Prefer `href` and structural selectors over `title` / `aria-label`, which are localized.
