# Third-party notices

PPHTML-BD bundles the following openly licensed works. Their licences apply to those files; the MIT licence in `LICENSE` covers the rest of the project.

## Fonts (`assets/fonts`) — SIL Open Font License 1.1

Subsets (fewer characters, otherwise unchanged) of: Noto Sans KR, Noto Serif KR, Pretendard, Inter, Roboto, Open Sans, Geist, IBM Plex Sans KR.
Copyright statements of each font are in [`assets/fonts/LICENSE-fonts.txt`](assets/fonts/LICENSE-fonts.txt). Licence text: https://openfontlicense.org

## Build tool (`assets/tools/fonttool.js`)

harfbuzzjs (HarfBuzz) and pako, both MIT (HarfBuzz: Old MIT). It cuts fonts down to the characters a page uses. It runs in the browser that builds a deck, never inside a presentation.

## Theme values

Theme values in `assets/kit/theme-material.css`, `theme-fluent.css`, `theme-carbon*.css`, `theme-cloudscape.css`, `theme-primer*.css` are derived from the public design-token packages of those design systems (`@material/material-color-utilities` Apache-2.0, `@fluentui/tokens` MIT, `@carbon/themes` Apache-2.0, `@cloudscape-design/design-tokens` Apache-2.0, `@primer/primitives` MIT). They are not official material of those companies and carry no logos or trademarks.

The scripts that rebuild these files are in `dev/` (see `dev/README.md`).
