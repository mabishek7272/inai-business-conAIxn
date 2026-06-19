ScanButton from inai-design-system. Use via `window.InaiDS.ScanButton` (bundle loaded from the root `_ds_bundle.js`).

The hero action of the app: a gold, shimmering button that launches the
business-card scanner. There is only one per screen.

## Props

```ts
interface ScanButtonProps {
  /** Click handler — opens the card scanner. */
  onPress?: () => void;
  /** Stretch to the full width of the container. */
  fullWidth?: boolean;
  /** Button text. Defaults to "Scan Card". */
  label?: string;
}
```

## Examples

### Default

```jsx
() => (
  <div style={{ width: 320 }}>
    <ScanButton onPress={() => {}} />
  </div>
)
```

### CustomLabel

```jsx
() => (
  <div style={{ width: 320 }}>
    <ScanButton label="Scan Business Card" onPress={() => {}} />
  </div>
)
```
