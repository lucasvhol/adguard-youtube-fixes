<div align="center">

<img src="assets/icon.svg" alt="YouTube Fixes icon" width="112" height="112">

# YouTube Fixes for AdGuard

**Make YouTube subscriptions-first. No algorithmic home, no Shorts, no rabbit holes.**

[![Build](https://github.com/lucasvhol/adguard-youtube-fixes/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/lucasvhol/adguard-youtube-fixes/actions/workflows/build.yml)
[![License: MIT](https://img.shields.io/github/license/lucasvhol/adguard-youtube-fixes?color=14b8a6)](LICENSE)
[![AdGuard filter](https://img.shields.io/badge/AdGuard-custom%20filter-68bc71)](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Ffull.txt&title=YouTube%20Fixes%20%28Full%29)
[![Last commit](https://img.shields.io/github/last-commit/lucasvhol/adguard-youtube-fixes?color=4338ca)](https://github.com/lucasvhol/adguard-youtube-fixes/commits/main)

[Install](#quick-install) · [What changes](#what-changes) · [Choosing lists](#choosing-lists) · [Known limitations](#known-limitations) · [Troubleshooting](#troubleshooting) · [Development](#development)

</div>

---

YouTube Fixes is a set of custom AdGuard filters that strip the recommendation machinery out of YouTube. The home page becomes your subscriptions feed, Shorts open in the normal player or disappear, the watch page loses its related column and end screen, and the left menu keeps only what you actually use.

Every fix is a separate feature. Take a ready-made preset, stack themed groups, or build your own list with your own settings.

## Quick install

<!-- generated:presets:start -->
| | Preset | What you get | Fixes | Trusted | Install |
|---|---|---|:---:|:---:|---|
| 🌱 | **Minimal** | Only removes the algorithmic home and Shorts, YouTube otherwise untouched. | 5 | ✅ | [**Subscribe**](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Fminimal.txt&title=YouTube%20Fixes%20%28Minimal%29) |
| 🎯 | **Focus** | Subscriptions-first with a distraction-free watch page and a clean menu. | 13 | ✅ | [**Subscribe**](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Ffocus.txt&title=YouTube%20Fixes%20%28Focus%29) |
| ⭐ | **Full** | Recommended. Every stable fix, nothing experimental. | 18 | ✅ | [**Subscribe**](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Ffull.txt&title=YouTube%20Fixes%20%28Full%29) |
| 🛡️ | **Full without JS** | Every stable group minus features that need a trusted list. Install without the trusted flag. | 14 | — | [**Subscribe**](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Ffull-no-js.txt&title=YouTube%20Fixes%20%28Full%20without%20JS%29) |
| 🚀 | **Everything** | Full plus experimental features, including DeArrow (third-party API). | 21 | ✅ | [**Subscribe**](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fpresets%2Feverything.txt&title=YouTube%20Fixes%20%28Everything%29) |
<!-- generated:presets:end -->

> [!IMPORTANT]
> Subscribe to **one** preset. In AdGuard's add-filter dialog, turn on **Trusted** for any list marked ✅, otherwise its JavaScript rules (redirects, hide watched, autoplay) silently do nothing. **Full without JS** is the only preset that works without Trusted.

## What changes

<!-- generated:features:start -->
| | Fix | What it does | Trusted |
|---|---|---|:---:|
| 🏠 | **Subscriptions as home**<br><sub>`subscriptions-home`</sub> | Redirects the YouTube home page to your subscriptions feed, in place and on logo or menu clicks. | ✅ |
| 🏠 | **Sidebar without Home**<br><sub>`guide-hide-home`</sub> | Hides the Home entry in the full and mini sidebar. Works without JS, pair with subscriptions-home for the redirect. | — |
| 🏠 | **Shorts in the normal player**<br><sub>`shorts-redirect`</sub> | Rewrites /shorts/&lt;id&gt; to /watch?v=&lt;id&gt; so Shorts open in the regular player with seek bar and speed control. | ✅ |
| 🏠 | **Hide Shorts**<br><sub>`hide-shorts`</sub> | Hides Shorts shelves, Shorts items in feeds and search, and the Shorts sidebar entry. | — |
| 📺 | **Hide related videos**<br><sub>`hide-related-sidebar`</sub> | Hides the recommended videos column on the watch page. Playlist panel and live chat stay visible. | — |
| 📺 | **Center watch page**<br><sub>`center-watch-layout`</sub> | Collapses the empty right column on the watch page and centers the player, title and comments. The column comes back when a playlist, live chat or side panel (transcript, description) is open.<br><sub>Needs `hide-related-sidebar`</sub> | — |
| 📺 | **Hide endscreen and cards**<br><sub>`hide-endscreen`</sub> | Hides the end-of-video recommendation grid, autoplay up-next overlay, endscreen elements and info cards. | — |
| 📺 | **Autoplay off**<br><sub>`autoplay-off`</sub> | Switches the player's autoplay toggle off if YouTube turned it back on. | ✅ |
| 📥 | **Hide watched videos**<br><sub>`hide-watched`</sub> | Hides videos whose watch progress is at or above a threshold, turning Subscriptions into an inbox. | ✅ |
| 📥 | **Hide mixes**<br><sub>`hide-feed-mixes`</sub> | Hides auto-generated Mix playlists from feeds and the related column. | — |
| 📥 | **Grid density**<br><sub>`grid-density`</sub> | Sets how many videos appear per row in the home, subscriptions and channel grids. | — |
| 🧭 | **Sidebar without Explore**<br><sub>`guide-hide-explore`</sub> | Hides the Explore section of the left sidebar (Music, Movies, Gaming, News, Sports, Podcasts, Shopping, Playables). | — |
| 🧭 | **Sidebar without More from YouTube**<br><sub>`guide-hide-more-from-youtube`</sub> | Hides the More from YouTube section of the left sidebar (Premium, Studio, Music, Kids). | — |
| 🧭 | **Sidebar You section trimmed**<br><sub>`guide-hide-you-extras`</sub> | Keeps History, Playlists, Watch later, Liked videos and Downloads in the You section, hides creator and shopping extras (Your videos, Your clips, Your courses). | — |
| 🧭 | **Sidebar without footer**<br><sub>`guide-hide-footer`</sub> | Hides the legal, press and copyright links at the bottom of the left sidebar. | — |
| 🎣 | **Lowercase titles**<br><sub>`lowercase-titles`</sub> | Renders video titles in lowercase to neutralize ALL-CAPS clickbait. | — |
| 🎣 | **Disable hover previews**<br><sub>`disable-hover-previews`</sub> | Stops thumbnails from auto-playing a preview when the mouse hovers over them. | — |
| 🔒 | **Strip tracking params**<br><sub>`strip-tracking-params`</sub> | Removes share tracking (si) and search attribution (pp) parameters from YouTube URLs. | — |
| 🧪 | **Hide feed shelves (aggressive)**<br><sub>`hide-feed-shelves`</sub> | Removes every section shelf from the subscriptions grid, such as Most relevant, news and Shorts shelves. | — |
| 🧪 | **Prune related results (experimental)**<br><sub>`prune-related-responses`</sub> | Strips related videos from the watch-next API response so they are never rendered. Only affects in-app navigation, not the first page load. | — |
| 🧪 | **DeArrow titles (experimental)**<br><sub>`dearrow-titles`</sub> | Replaces clickbait titles with crowd-sourced ones from the DeArrow API, using k-anonymous hash-prefix lookups. | ✅ |
| 🔤 | **Title case titles**<br><sub>`title-case-titles`</sub> | Capitalizes the first letter of each word in video titles. Alternative to lowercase titles. | ✅ |
| 🔤 | **Sentence case titles**<br><sub>`sentence-case-titles`</sub> | Capitalizes only the first letter of each video title. Alternative to lowercase titles. | ✅ |
<!-- generated:features:end -->

## Installation

### 1. Allow AdGuard JavaScript rules

**AdGuard for Windows, macOS or Android:** nothing to do.

**AdGuard browser extension on Chrome 138 or newer:**

1. Open `chrome://extensions`.
2. Open **Details** on **AdGuard AdBlocker**.
3. Turn on **Allow user scripts**.

For other browsers, see [AdGuard's user scripts documentation](https://adguard.com/kb/adguard-browser-extension/user-scripts-api/).

### 2. Add the filter

Use a **Subscribe** link from [Quick install](#quick-install) and turn on **Trusted** in the dialog. To add a list by hand, open **AdGuard Settings → Filters → Custom filters → Add custom filter**, paste its URL, turn on **Trusted**, save, and reload YouTube.

Every URL follows the same pattern:

```text
https://raw.githubusercontent.com/lucasvhol/adguard-youtube-fixes/main/dist/<presets|groups|features>/<id>.txt
```

[`dist/INDEX.md`](dist/INDEX.md) lists every preset and group with its full URL. AdGuard refreshes subscriptions from this repository automatically.

## Choosing lists

There are four ways to subscribe. Pick **one**, because overlapping lists run the same rules twice.

| Approach | Best for | Lists |
|---|---|---|
| ⭐ **Preset** | Most people. One subscription, done. | `dist/presets/` |
| 🧱 **Groups** | Picking whole areas, like only the sidebar and watch page. Groups never overlap, so any combination is safe. | `dist/groups/` |
| 🛠️ **Custom** | Your own selection with your own settings, built from your fork. | `dist/youtube-fixes.txt` |
| 🔬 **Single fixes** | Full manual control, one list per fix. | `dist/features/` |

<details>
<summary><b>Groups</b>, stack as many as you like</summary>

<br>

<!-- generated:groups:start -->
| | Group | Fixes | Trusted | Install |
|---|---|---|:---:|---|
| 🏠 | **Home and Shorts**<br><sub>No algorithmic home page and no Shorts.</sub> | `subscriptions-home`<br>`guide-hide-home`<br>`shorts-redirect`<br>`hide-shorts` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fhome.txt&title=YouTube%20Fixes%20%28Home%20and%20Shorts%29) |
| 📺 | **Watch page**<br><sub>No related column, centered layout, no endscreen, autoplay off.</sub> | `hide-related-sidebar`<br>`center-watch-layout`<br>`hide-endscreen`<br>`autoplay-off` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fwatch-page.txt&title=YouTube%20Fixes%20%28Watch%20page%29) |
| 📥 | **Feed**<br><sub>Subscriptions as an inbox, no mixes, denser grid.</sub> | `hide-watched`<br>`hide-feed-mixes`<br>`grid-density` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Ffeed.txt&title=YouTube%20Fixes%20%28Feed%29) |
| 🧭 | **Sidebar**<br><sub>Left menu reduced to subscriptions, library and settings.</sub> | `guide-hide-explore`<br>`guide-hide-more-from-youtube`<br>`guide-hide-you-extras`<br>`guide-hide-footer` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fsidebar.txt&title=YouTube%20Fixes%20%28Sidebar%29) |
| 🎣 | **Anti-clickbait**<br><sub>Lowercase titles and no hover previews.</sub> | `lowercase-titles`<br>`disable-hover-previews` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fanti-clickbait.txt&title=YouTube%20Fixes%20%28Anti-clickbait%29) |
| 🔒 | **Privacy**<br><sub>Strips tracking params from YouTube URLs.</sub> | `strip-tracking-params` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fprivacy.txt&title=YouTube%20Fixes%20%28Privacy%29) |
| 🧪 | **Experimental**<br><sub>Opt-in extras with trade-offs, see README before enabling.</sub> | `hide-feed-shelves`<br>`prune-related-responses`<br>`dearrow-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fexperimental.txt&title=YouTube%20Fixes%20%28Experimental%29) |
| 🔤 | **Title case**<br><sub>Alternative capitalization: Hey This Is My Video. Choose only one title style.</sub> | `title-case-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Ftitle-case.txt&title=YouTube%20Fixes%20%28Title%20case%29) |
| 🔤 | **Sentence case**<br><sub>Alternative capitalization: Hey this is my video. Choose only one title style.</sub> | `sentence-case-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Fgroups%2Fsentence-case.txt&title=YouTube%20Fixes%20%28Sentence%20case%29) |
<!-- generated:groups:end -->

</details>

<details>
<summary><b>Single fixes</b>, one list each</summary>

<br>

Single lists use default settings. A fix that needs another one says so in its header, for example `center-watch-layout` needs `hide-related-sidebar`.

**Title capitalization:** choose one style: `lowercase-titles` (hey this is my video, the existing preset default), `title-case-titles` (Hey This Is My Video), or `sentence-case-titles` (Hey this is my video). The two alternatives require a trusted filter and can be added to the Full preset; they cancel its lowercase CSS rule. Do not subscribe to both alternatives together. In custom builds, disable `lowercase-titles` and enable just one alternative. Avoid combining either with DeArrow if you want consistent capitalization.

<!-- generated:single:start -->
| | Fix | Trusted | Install |
|---|---|:---:|---|
| 🏠 | `guide-hide-home` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fguide-hide-home.txt&title=YouTube%20Fixes%20%28Sidebar%20without%20Home%29) |
| 🏠 | `hide-shorts` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-shorts.txt&title=YouTube%20Fixes%20%28Hide%20Shorts%29) |
| 🏠 | `shorts-redirect` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fshorts-redirect.txt&title=YouTube%20Fixes%20%28Shorts%20in%20the%20normal%20player%29) |
| 🏠 | `subscriptions-home` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fsubscriptions-home.txt&title=YouTube%20Fixes%20%28Subscriptions%20as%20home%29) |
| 📺 | `autoplay-off` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fautoplay-off.txt&title=YouTube%20Fixes%20%28Autoplay%20off%29) |
| 📺 | `center-watch-layout` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fcenter-watch-layout.txt&title=YouTube%20Fixes%20%28Center%20watch%20page%29) |
| 📺 | `hide-endscreen` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-endscreen.txt&title=YouTube%20Fixes%20%28Hide%20endscreen%20and%20cards%29) |
| 📺 | `hide-related-sidebar` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-related-sidebar.txt&title=YouTube%20Fixes%20%28Hide%20related%20videos%29) |
| 📥 | `grid-density` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fgrid-density.txt&title=YouTube%20Fixes%20%28Grid%20density%29) |
| 📥 | `hide-feed-mixes` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-feed-mixes.txt&title=YouTube%20Fixes%20%28Hide%20mixes%29) |
| 📥 | `hide-watched` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-watched.txt&title=YouTube%20Fixes%20%28Hide%20watched%20videos%29) |
| 🧭 | `guide-hide-explore` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fguide-hide-explore.txt&title=YouTube%20Fixes%20%28Sidebar%20without%20Explore%29) |
| 🧭 | `guide-hide-footer` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fguide-hide-footer.txt&title=YouTube%20Fixes%20%28Sidebar%20without%20footer%29) |
| 🧭 | `guide-hide-more-from-youtube` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fguide-hide-more-from-youtube.txt&title=YouTube%20Fixes%20%28Sidebar%20without%20More%20from%20YouTube%29) |
| 🧭 | `guide-hide-you-extras` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fguide-hide-you-extras.txt&title=YouTube%20Fixes%20%28Sidebar%20You%20section%20trimmed%29) |
| 🎣 | `disable-hover-previews` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fdisable-hover-previews.txt&title=YouTube%20Fixes%20%28Disable%20hover%20previews%29) |
| 🎣 | `lowercase-titles` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Flowercase-titles.txt&title=YouTube%20Fixes%20%28Lowercase%20titles%29) |
| 🔒 | `strip-tracking-params` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fstrip-tracking-params.txt&title=YouTube%20Fixes%20%28Strip%20tracking%20params%29) |
| 🧪 | `dearrow-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fdearrow-titles.txt&title=YouTube%20Fixes%20%28DeArrow%20titles%20%28experimental%29%29) |
| 🧪 | `hide-feed-shelves` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fhide-feed-shelves.txt&title=YouTube%20Fixes%20%28Hide%20feed%20shelves%20%28aggressive%29%29) |
| 🧪 | `prune-related-responses` | — | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fprune-related-responses.txt&title=YouTube%20Fixes%20%28Prune%20related%20results%20%28experimental%29%29) |
| 🔤 | `title-case-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Ftitle-case-titles.txt&title=YouTube%20Fixes%20%28Title%20case%20titles%29) |
| 🔤 | `sentence-case-titles` | ✅ | [Subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fraw.githubusercontent.com%2Flucasvhol%2Fadguard-youtube-fixes%2Fmain%2Fdist%2Ffeatures%2Fsentence-case-titles.txt&title=YouTube%20Fixes%20%28Sentence%20case%20titles%29) |
<!-- generated:single:end -->

</details>

<details>
<summary><b>Custom build</b> with your own settings</summary>

<br>

Fork the repository and edit [`config.toml`](config.toml). `base` picks the starting preset, and each `[features.<id>]` block switches a fix on or off or changes its settings. On push, the **build** workflow regenerates `dist/youtube-fixes.txt` in your fork. Subscribe to that file.

```toml
base = "focus"

[features.hide-watched]
enabled = true
threshold = 50                              # hide anything at least half watched
pages = ["/feed/subscriptions", "/@"]       # also on channel pages

[features.autoplay-off]
enabled = false
```

Available settings:

<!-- generated:params:start -->
| Fix | Param | Default |
|---|---|---|
| `dearrow-titles` | `api` | `"https://sponsor.ajay.app"` |
| `dearrow-titles` | `show_original_on_hover` | `true` |
| `dearrow-titles` | `min_votes` | `0` |
| `grid-density` | `items_per_row` | `5` |
| `hide-watched` | `threshold` | `90` |
| `hide-watched` | `pages` | `["/feed/subscriptions"]` |
| `subscriptions-home` | `target` | `"/feed/subscriptions"` |
<!-- generated:params:end -->

The build fails on unknown fixes, unknown or wrongly typed settings, and on a fix whose dependency is switched off.

</details>

## Compatibility

| Platform | Support |
|---|---|
| AdGuard for Windows / macOS / Android | ✅ Full |
| AdGuard browser extension (Chrome, Edge) | ✅ With **Allow user scripts** on |
| AdGuard browser extension (Firefox) | ✅ Full |
| AdGuard for Safari / iOS | ⚠️ Basic cosmetic rules only |
| AdGuard DNS / AdGuard Home | ❌ No cosmetic or JavaScript rules |
| uBlock Origin, Brave, other blockers | ⚠️ Part of the cosmetic rules may work, untested |

## Known limitations

- **YouTube changes often.** Rules target YouTube's internal component names, which change a few times a year and are sometimes A/B tested. A fix can stop matching until its selector is updated.
- **Home redirect.** A click on the logo or Home reloads the page into your subscriptions instead of switching in place, which takes a fraction of a second longer.
- **Center watch page.** The player keeps YouTube's size and moves to the middle. It does not grow into the freed space.
- **Hide watched.** It needs watch history on, since YouTube only shows progress bars for history it keeps.
- **Lowercase titles.** Names and acronyms are lowercased too.
- **Prune related results** *(experimental)*. It only works when you move between videos inside YouTube, not on the first page load. Keep **Hide related videos** on alongside it.
- **DeArrow titles** *(experimental)*. Lookups go to `sponsor.ajay.app` using only a 4-character SHA-256 prefix of each video ID, shared by many videos. Videos without a community title keep the original.
- **Mobile site.** `m.youtube.com` and the YouTube apps are not covered.

## Troubleshooting

<details>
<summary><b>The redirects or hide-watched do nothing</b></summary>

<br>

Check that the subscription is marked **Trusted** and, on Chrome 138+, that **Allow user scripts** is on for AdGuard. Reload YouTube afterward. Lists marked ✅ in the tables need both.

</details>

<details>
<summary><b>Something hidden is back</b></summary>

<br>

YouTube probably renamed a component. Right-click the element, choose **Inspect**, and [open an issue](https://github.com/lucasvhol/adguard-youtube-fixes/issues) with a screenshot of the highlighted element and its parents in DevTools.

</details>

<details>
<summary><b>I need the Home feed for a moment</b></summary>

<br>

Turn the subscription off in AdGuard, or pause AdGuard protection for youtube.com from the extension popup. The Home feed is back on the next reload.

</details>

<details>
<summary><b>See which rules are applied</b></summary>

<br>

Open **AdGuard → Filtering log** (desktop apps) or **AdGuard extension → Filtering log**, reload YouTube, and filter by `youtube`. Rules from this project show the list title, for example `YouTube Fixes / Preset / Full`.

</details>

<details>
<summary><b>Uninstall</b></summary>

<br>

Open **AdGuard → Settings → Filters → Custom filters** and remove the YouTube Fixes subscriptions.

</details>

## Development

Each fix is a folder in `features/`. `build.py` compiles them into every list in `dist/` and rewrites the generated tables in this README, and all of it is committed so subscriptions can load it straight from GitHub.

```bash
python build.py             # regenerate dist/ and the README tables
python build.py --check     # fail if anything generated is out of date (CI runs this)
```

| Path | Purpose |
|---|---|
| `features/<id>/feature.toml` | Name, description, `trusted`, `default_enabled`, `requires`, `[params]` |
| `features/<id>/rules.txt` | AdGuard rules, `{{param}}` placeholders allowed |
| `features/<id>/script.js` | Optional JS, minified into one `#%#` rule, settings read from `__CONFIG__` |
| `groups.toml` | Disjoint groups and the presets built from them |
| `config.toml` | Custom list, a base preset plus overrides |
| `build.py` | Compiles everything, validates groups, presets and dependencies |
| `dist/` | Generated lists, never edit by hand |
| `assets/` | Project icon |

### Adding a fix

1. Create `features/<new-id>/feature.toml` with at least `name` and `description`.
2. Add `rules.txt`, `script.js`, or both.
3. Put it in exactly one group in `groups.toml`.
4. Run `python build.py` (Python 3.11+, plus Node.js for `script.js` fixes).

Rules for contributors:

- Prefer `href` and structural selectors over `title` or `aria-label`, which change with the UI language.
- YouTube enforces Trusted Types. Build DOM with `textContent` and `createElement`, never `innerHTML`.
- Edit `features/`, `groups.toml` and the hand-written parts of this README, never `dist/` or the generated tables.

CI runs on Python 3.12 and Node.js 22.

## Credits

- [DeArrow](https://dearrow.ajay.app/) by Ajay Ramachandran: community titles used by the experimental DeArrow fix, through its public API.
- [AdGuard documentation](https://adguard.com/kb/general/ad-filtering/create-own-filters/) and [AdGuard Scriptlets](https://github.com/AdguardTeam/Scriptlets): filter syntax, `$urltransform` and trusted scriptlets.
- [Original Language for AdGuard](https://github.com/lucasvhol/adguard-original-language): the sister project that stops YouTube's automatic translations and AI dubbing. Works side by side with this one.

## License

[MIT](LICENSE) © 2026 lucasvhol
