InputField from inai-design-system. Use via `window.InaiDS.InputField` (bundle loaded from the root `_ds_bundle.js`).

The INAI text input: uppercase label, dark filled field, gold focus ring, and
an optional password reveal toggle. Errors recolour the border and add a message.

## Props

```ts
interface InputFieldProps {
  /** Field label, rendered uppercase above the input. */
  label?: string;
  /** Error message — turns the border red and shows the text below. */
  error?: string;
  /** Helper text shown below the input when there is no error. */
  hint?: string;
  /** Render a password input with a show/hide toggle. */
  isPassword?: boolean;
  /** Placeholder text. */
  placeholder?: string;
  /** Controlled value. */
  value?: string;
  /** Change handler (receives the raw string value). */
  onChangeText?: (value: string) => void;
}
```

## Examples

### Default

```jsx
() => (
  <div style={{ width: 320 }}>
    <InputField label="Full Name" placeholder="Jane Doe" />
  </div>
)
```

### Password

```jsx
() => (
  <div style={{ width: 320 }}>
    <InputField label="Password" placeholder="••••••••" isPassword />
  </div>
)
```

### WithError

```jsx
() => (
  <div style={{ width: 320 }}>
    <InputField label="Email" placeholder="you@company.com" error="Enter a valid work email" />
  </div>
)
```

### WithHint

```jsx
() => (
  <div style={{ width: 320 }}>
    <InputField label="Company" placeholder="Acme Inc." hint="Used to enrich the contact" />
  </div>
)
```
