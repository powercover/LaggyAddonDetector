# Laggy Addon Detector on CurseForge and Wago

What goes on each project page. The description is the same Markdown on both:
[description.md](description.md). Nothing in this folder ships with the addon.

| Field | Value |
| --- | --- |
| Name | Laggy Addon Detector |
| CurseForge | [laggy-addon-detector](https://www.curseforge.com/wow/addons/laggy-addon-detector), project ID 1697012 |
| Wago | [rN4rWwKD](https://addons.wago.io/addons/rN4rWwKD) |
| Summary (141 characters) | Finds the addon behind lag and stutter: live CPU per addon, slow frames logged with the culprit, memory growth, and optional on-screen stats. |
| Short summary, if a field is shorter (99 characters) | Find the addon behind the stutter: live CPU per addon, slow frames with the culprit, memory growth. |
| Description | [description.md](description.md), as Markdown |
| Logo | [icon-400.png](icon-400.png) (CurseForge asks for 400 x 400), or [icon-512.png](icon-512.png). For a moving logo where a site accepts one, [emblem-thumb.gif](emblem-thumb.gif) is the same loop under the 1024 KB thumbnail limit (256 x 256). `emblem.gif` is too big for that field |
| License | All Rights Reserved |
| Game | World of Warcraft: Retail (12.1.5, 12.1.7 and 12.2.0, Midnight) and WoW Forever (1.60.1 and 1.60.2) |
| Source code | `https://github.com/powercover/LaggyAddonDetector` |
| Issues | `https://github.com/powercover/LaggyAddonDetector/issues` |

## Images

Upload to each project's image gallery, then put its address in description.md in place of the
placeholder.

| Placeholder | Image |
| --- | --- |
| `IMAGE_EMBLEM` | [emblem.gif](emblem.gif) (400 x 400): the animated logo, a 5-second loop on a clear background. [emblem.webp](emblem.webp) is the same loop in full colour at a fifth of the size, but not for CurseForge: its moderation page warns of a bug with WebP images |
| `IMAGE_OVERVIEW` | [overview.png](overview.png) (2560 x 1440): the window, the slow frame log, the minimap popup and the on-screen stats, each part labelled. Other addons appear only as generic stand-ins |

### Gallery addresses

As uploaded to each site. [description-curseforge.md](description-curseforge.md) and
[description-wago.md](description-wago.md) are `description.md` with these in place of the
placeholders, without the animated logo. The live pages were edited by hand, so they may differ.

| Placeholder | CurseForge | Wago |
| --- | --- | --- |
| `IMAGE_EMBLEM` | address not recorded | address not recorded |
| `IMAGE_OVERVIEW` | https://media.forgecdn.net/attachments/2156/375/overview-png.png | https://cdn.wago.io/gallery/wvmcyh84IPf2dgq6u643l2jUchcbhrbiP75GHsDJ.png |

## Regenerating

From the addon folder:

- `python tools/make_icon.py`: `Icon.tga` and `Media/LogoCalm.tga`, `Media/LogoSpike.tga` for the
  game, and `icon-400.png`, `icon-512.png`, `emblem.gif`, `emblem.webp` here.
- `python tools/make_icons.py`: the window's small icons, in `Media/Icons`.
- `python tools/make_overview.py`: `overview.png`, after the UI changes.
