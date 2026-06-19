InaiLogo from inai-design-system. Use via `window.InaiDS.InaiLogo` (bundle loaded from the root `_ds_bundle.js`).

The INAI gold wordmark. Use `lg` for splash/auth screens, `sm` inline in headers.

## Props

```ts
interface InaiLogoProps {
  /** Wordmark size. */
  size?: "sm" | "md" | "lg";
  /** Show the "BUILD CONNECTION" tagline beside the mark. */
  showTagline?: boolean;
}
```

## Examples

### Large

```jsx
() => <InaiLogo size="lg" />
```

### WithTagline

```jsx
() => <InaiLogo size="md" showTagline />
```

### Medium

```jsx
() => <InaiLogo size="md" />
```

### Small

```jsx
() => <InaiLogo size="sm" />
```
