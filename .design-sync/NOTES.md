# INAI Design System — sync notes

## What this package is
- `web-ds/` is a **web-React port** of the INAI mobile UI (`mobile/src/components/ui/*` + `mobile/src/lib/theme.ts`). The mobile app itself is React Native and cannot be synced to Claude Design directly (no browser-React render target). This package exists solely as the design-system source for `/design-sync`.
- 7 components: GoldButton, ScanButton, InputField, LabelChip, ContactCard, Toast, InaiLogo.

## Build
- `cfg.buildCmd` = `npm --prefix web-ds run build` → emits `dist/index.es.js` (esbuild IIFE-able ESM, react external), `dist/*.d.ts` (tsc), and `dist/ds.css` (concat of `src/tokens.css` + `src/components.css`).
- Converter entry: `--entry ./web-ds/dist/index.es.js --node-modules ./web-ds/node_modules`.

## Config gotchas (so a future sync doesn't re-learn them)
- **Tokens ship via `cssEntry`, not `tokensGlob`.** `copyTokens` only fires for a *separate* `tokensPkg`; our tokens live in the same package, so they're concatenated into `dist/ds.css` (the `build:css` step) and `cssEntry` points there. The `:root` token block then lands in `_ds_bundle.css` and reaches designs through the `styles.css` closure. Do NOT set `tokensGlob` — it silently no-ops without `tokensPkg` and tokens vanish (`[TOKENS_MISSING]`).
- **ContactCard uses `cardMode: column`** (cfg.overrides) — its cards are ~380px wide and trip `[GRID_OVERFLOW]` in the default grid.
- Icons (`Camera`, `Eye`/`EyeOff`) come from `lucide-react` (web), bundled into dist — not external.

## Render check
- Playwright + Chromium installed under `.ds-sync/` (gitignored). `~/.cache/ms-playwright` → `C:\Users\acer\AppData\Local\ms-playwright` (chromium-1228, playwright 1.x).

## Known render warns
- None outstanding. Last validate exited 0 with no warns after the tokens fix + ContactCard column override.

## Re-sync risks (watch-list)
- **Source drift**: this is a hand-port, not generated from the RN components. If `mobile/src/components/ui/*` or `mobile/src/lib/theme.ts` change, `web-ds/` will NOT auto-update — re-port by hand and rebuild. The previews and tokens encode the mobile design as of 2026-06-19.
- `dist/` is committed-by-build, not by hand; always run `cfg.buildCmd` before the converter on re-sync.
- If `typescript` is added to `.ds-sync/node_modules`, validate's `.d.ts` parse check will start running (currently skipped) — a new pass, not a regression.
