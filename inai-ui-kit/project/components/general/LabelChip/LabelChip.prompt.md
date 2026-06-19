LabelChip from inai-design-system. Use via `window.InaiDS.LabelChip` (bundle loaded from the root `_ds_bundle.js`).

A pill-shaped tag used to categorise contacts. Tinted when unselected, solid
when selected; the accent colour is driven by `colour`.

## Props

```ts
interface LabelChipProps {
  /** Chip text. */
  label: string;
  /** Filled (selected) vs. tinted-outline (unselected). */
  selected?: boolean;
  /** Click handler. */
  onPress?: () => void;
  /** Override the chip's accent colour (hex). Defaults to INAI gold. */
  colour?: string;
  /** `sm` for dense lists (e.g. inside ContactCard), `md` elsewhere. */
  size?: "sm" | "md";
}
```

## Examples

### Unselected

```jsx
() => <LabelChip label="Investor" onPress={() => {}} />
```

### Selected

```jsx
() => <LabelChip label="Hot Lead" selected onPress={() => {}} />
```

### Coloured

```jsx
() => (
  <div style={{ display: "flex", flexWrap: "wrap" }}>
    <LabelChip label="CEO" colour="#D4AF37" selected />
    <LabelChip label="Engineering" colour="#2ECC71" />
    <LabelChip label="Follow Up" colour="#E74C3C" />
    <LabelChip label="VC" colour="#B22222" selected />
  </div>
)
```

### Small

```jsx
() => (
  <div style={{ display: "flex" }}>
    <LabelChip label="New" size="sm" colour="#D4AF37" selected />
    <LabelChip label="Tech" size="sm" colour="#2ECC71" />
  </div>
)
```
