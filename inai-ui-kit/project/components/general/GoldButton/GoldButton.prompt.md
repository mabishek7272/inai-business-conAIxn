GoldButton from inai-design-system. Use via `window.InaiDS.GoldButton` (bundle loaded from the root `_ds_bundle.js`).

The primary INAI call-to-action. Solid gold (`primary`) for the main action on
a screen; `outline`/`destructive`/`ghost` for secondary and dangerous actions.

## Props

```ts
interface GoldButtonProps {
  /** Button text. */
  label: string;
  /** Click handler. */
  onPress?: () => void;
  /** Shows a spinner and disables interaction. */
  loading?: boolean;
  /** Disables the button. */
  disabled?: boolean;
  /** Visual style. `primary` is the solid gold CTA. */
  variant?: "primary" | "outline" | "destructive" | "ghost";
  /** Stretch to the full width of the container. */
  fullWidth?: boolean;
}
```

## Examples

### Primary

```jsx
() => <GoldButton label="Save Contact" onPress={() => {}} />
```

### Outline

```jsx
() => (
  <GoldButton label="Edit Profile" variant="outline" onPress={() => {}} />
)
```

### Destructive

```jsx
() => (
  <GoldButton label="Delete Contact" variant="destructive" onPress={() => {}} />
)
```

### Ghost

```jsx
() => <GoldButton label="Cancel" variant="ghost" onPress={() => {}} />
```

### Loading

```jsx
() => <GoldButton label="Saving…" loading onPress={() => {}} />
```

### FullWidth

```jsx
() => (
  <div style={{ width: 320 }}>
    <GoldButton label="Continue" fullWidth onPress={() => {}} />
  </div>
)
```
