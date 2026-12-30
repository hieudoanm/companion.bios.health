# Asset notes

`assets/branding/svg/` contains the editable vector masters. Generated rasters
live in `assets/branding/png/` and package `public/` directories; do not edit
generated files directly.

## Conventions

- Keep the mark flat and geometric; use the existing dark navy, teal, blue, and
  off-white palette.
- The mark is original to BIOS Companion: neural pathway + signal nodes +
  cardiac pulse. Do not copy BIOS Health trademarks, logos, marble artwork, or
  brand assets.
- `logo.svg` is the canonical app mark; `favicon.svg`, `square.svg`, and
  `og.svg` are derived layouts.
- Run `assets/svg-to-png.sh` and `assets/sync-assets.sh` after changing a
  vector master.
