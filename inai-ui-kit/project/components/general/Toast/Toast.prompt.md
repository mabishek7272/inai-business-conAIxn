Toast from inai-design-system. Use via `window.InaiDS.Toast` (bundle loaded from the root `_ds_bundle.js`).

A transient status banner. In the app it animates in from the top and
auto-dismisses; here it renders its resting (visible) state.

## Props

```ts
interface ToastProps {
  /** Message text. */
  message: string;
  /** Semantic style: green success, red error, gold info. */
  type?: "success" | "error" | "info";
}
```

## Examples

### Success

```jsx
() => <Toast message="Contact saved to your network" type="success" />
```

### Error

```jsx
() => <Toast message="Couldn't reach the server" type="error" />
```

### Info

```jsx
() => <Toast message="Enriching contact in the background…" type="info" />
```
