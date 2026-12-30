# Assets

Canonical brand assets for BIOS Companion.

| Path            | Purpose                                  |
| --------------- | ---------------------------------------- |
| `branding/svg/` | Editable vector masters                  |
| `branding/png/` | Generated raster versions of the masters |

The mark is original to this project: a stylized peripheral neural pathway,
signal nodes, and a cardiac pulse. It does not reuse BIOS Health branding.

## Scripts

```bash
assets/svg-to-png.sh    # render every SVG master to a sibling PNG
assets/sync-assets.sh   # sync branding into package public directories
```

`sync-assets.sh` copies `logo.svg` and `favicon.svg` into the landing and Tauri
package public folders, renders web PNG/ICO assets, and invokes `tauri icon`.
Set `SKIP_TAURI_ICONS=1` to skip Tauri icon regeneration.
