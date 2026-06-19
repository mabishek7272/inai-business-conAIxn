ContactCard from inai-design-system. Use via `window.InaiDS.ContactCard` (bundle loaded from the root `_ds_bundle.js`).

The row used throughout INAI's contact lists: gold accent bar, initials avatar,
name / company / title, up to two labels, and a scan date. Supports a bulk-select
checkbox.

## Props

```ts
interface ContactCardProps {
  /** The contact to render. */
  contact: ContactCardContact;
  /** Tap handler (opens the contact). */
  onPress?: () => void;
  /** Show a selection checkbox (bulk-select mode). */
  selectable?: boolean;
  /** Selected state in bulk-select mode. */
  selected?: boolean;
  /** Selection toggle handler. */
  onSelect?: () => void;
}
```

## Examples

### Default

```jsx
() => (
  <div style={{ width: 380 }}>
    <ContactCard contact={base} onPress={() => {}} />
  </div>
)
```

### WithLabels

```jsx
() => (
  <div style={{ width: 380 }}>
    <ContactCard
      contact={{
        ...base,
        labels: [
          { id: "1", name: "Founder", colour: "#D4AF37" },
          { id: "2", name: "Hot Lead", colour: "#E74C3C" },
          { id: "3", name: "VC Intro", colour: "#2ECC71" },
        ],
      }}
      onPress={() => {}}
    />
  </div>
)
```

### Selected

```jsx
() => (
  <div style={{ width: 380 }}>
    <ContactCard
      contact={{
        name: "Marcus Lee",
        company: "Vertex Capital",
        job_title: "Partner",
        created_at: "2026-06-10T10:00:00Z",
        labels: [{ id: "1", name: "Investor", colour: "#D4AF37" }],
      }}
      selectable
      selected
      onSelect={() => {}}
    />
  </div>
)
```
