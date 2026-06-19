# INAI Design System

INAI is a **dark-theme, gold-accent** design system (a business-card scanner / contact-intelligence app). Components are React, import from `inai-design-system`, and style themselves via CSS classes that read CSS custom properties.

## Setup

No provider or wrapper is required. Import the stylesheet **once** at the app root so the tokens (`:root` variables) and component classes are available:

```jsx
import "inai-design-system/styles.css";
```

Without this stylesheet components render unstyled. There is no theme context to mount — the theme lives entirely in CSS variables defined on `:root`.

## Background — this is a dark UI

Components are designed for a **dark surface**. Place them on `var(--inai-bg-primary)` (`#0B0B0B`); group them on cards of `var(--inai-bg-surface)` (`#1A1A1A`). On a white page the dark components (e.g. `ContactCard`, `InputField`) still render correctly but look out of context — set the page/section background to a dark token.

## Styling idiom — tokens, not utility classes

This DS has **no utility-class framework**. Style components through their **props**, and style your own surrounding layout with the CSS variables below (`var(--token)`). Do not invent class names; the `inai-*` classes belong to the components.

**Colors**: `--inai-bg-primary` `--inai-bg-surface` `--inai-bg-elevated` `--inai-bg-input` · `--inai-gold` `--inai-gold-light` `--inai-gold-dark` (the brand accent) · `--inai-red` `--inai-red-light` · `--inai-text-primary` `--inai-text-secondary` `--inai-text-muted` · `--inai-border` · `--inai-success` `--inai-warning` `--inai-error`

**Spacing** (4/8/16/24/32/48): `--inai-space-xs` `--inai-space-sm` `--inai-space-md` `--inai-space-lg` `--inai-space-xl` `--inai-space-xxl`

**Radius**: `--inai-radius-sm` `--inai-radius-md` `--inai-radius-lg` `--inai-radius-xl` `--inai-radius-pill` `--inai-radius-full`

**Font sizes**: `--inai-font-display` `--inai-font-h1` `--inai-font-h2` `--inai-font-h3` `--inai-font-body` `--inai-font-body-sm` `--inai-font-caption`

## Components (7)

- **GoldButton** — primary CTA. `variant`: `primary` (solid gold) | `outline` | `destructive` | `ghost`; `loading`, `disabled`, `fullWidth`.
- **ScanButton** — the app's single hero action (gold, shimmering, camera icon). One per screen.
- **InputField** — labelled dark text input; `isPassword` adds a reveal toggle; `error` / `hint` below the field.
- **LabelChip** — pill tag for categorising contacts; `selected` fills it, `colour` sets the accent, `size` `sm`|`md`.
- **ContactCard** — contact list row: initials avatar, name/company/title, up to two `LabelChip`s, scan date, optional bulk-select checkbox.
- **Toast** — status banner; `type` `success` (green) | `error` (red) | `info` (gold).
- **InaiLogo** — gold "INAI" wordmark; `size` `sm`|`md`|`lg`, optional `showTagline`.

Read each component's `.d.ts` (props contract) and `.prompt.md` (usage) before composing. The full token/class source is `styles.css` and its imports.

## Idiomatic example

```jsx
import "inai-design-system/styles.css";
import { ScanButton, ContactCard, InaiLogo } from "inai-design-system";

export function Home() {
  return (
    <div style={{ background: "var(--inai-bg-primary)", minHeight: "100vh", padding: "var(--inai-space-lg)" }}>
      <InaiLogo size="md" showTagline />
      <div style={{ margin: "var(--inai-space-lg) 0" }}>
        <ScanButton onPress={() => {}} />
      </div>
      <ContactCard
        contact={{
          name: "Priya Nair",
          company: "Nuralx",
          job_title: "Co-Founder & CEO",
          created_at: "2026-06-12T10:00:00Z",
          labels: [{ id: "1", name: "Founder", colour: "#D4AF37" }],
        }}
        onPress={() => {}}
      />
    </div>
  );
}
```

# InaiDS (inai-design-system@1.0.0)

This design system is the published inai-design-system React library, bundled as a single
browser global. All 7 components are the real upstream code.

## Where things are

- `_ds_bundle.js` — the whole-DS bundle at the project root; loads every component to `window.InaiDS`. First line is a `/* @ds-bundle: … */` metadata header.
- `styles.css` — the single stylesheet entry: it `@import`s the tokens, fonts, and component styles (`_ds_bundle.css`). Link this one file.
- `components/<group>/<Name>/<Name>.prompt.md` (example JSX + variants), `<Name>.d.ts` (types), `<Name>.html` (variant grid).
- `tokens/*.css` — CSS custom properties, names verbatim from upstream.
- `fonts/` — `@font-face` files + `fonts.css` (when the package ships fonts).

For a specific component, `read_file("components/<group>/<Name>/<Name>.prompt.md")`.

## Loading

Add these two lines to your page once (React must be on the page first):

```html
<link rel="stylesheet" href="styles.css">
<script src="_ds_bundle.js"></script>
```

Components are then available at `window.InaiDS.*`. Mount into a dedicated child node (e.g. `<div id="ds-root">`), not the host page's own React root, so the two trees don't collide:

```jsx
const { ContactCard } = window.InaiDS;
ReactDOM.createRoot(document.getElementById('ds-root')).render(<ContactCard />);
```

## Tokens

36 CSS custom properties from inai-design-system. Names are
preserved verbatim from upstream. They are declared inside `_ds_bundle.css` (this DS ships one compiled stylesheet rather than separate token files).

- **color** (7): `--inai-bg-primary`, `--inai-bg-surface`, `--inai-bg-elevated`, …
- **spacing** (6): `--inai-space-xs`, `--inai-space-sm`, `--inai-space-md`, …
- **typography** (8): `--inai-font-display`, `--inai-font-h1`, `--inai-font-h2`, …
- **radius** (6): `--inai-radius-sm`, `--inai-radius-md`, `--inai-radius-lg`, …
- **other** (9): `--inai-gold`, `--inai-gold-light`, `--inai-gold-dark`, …

## Components

### general
- `ContactCard` — The row used throughout INAI's contact lists: gold accent bar, initials avatar,
- `GoldButton` — The primary INAI call-to-action. Solid gold (primary) for the main action on
- `InaiLogo` — The INAI gold wordmark. Use lg for splash/auth screens, sm inline in headers.
- `InputField` — The INAI text input: uppercase label, dark filled field, gold focus ring, and
- `LabelChip` — A pill-shaped tag used to categorise contacts. Tinted when unselected, solid
- `ScanButton` — The hero action of the app: a gold, shimmering button that launches the
- `Toast` — A transient status banner. In the app it animates in from the top and
