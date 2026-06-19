import React from "react";
import { LabelChip } from "./LabelChip";

export interface ContactCardLabel {
  id: string;
  name: string;
  colour?: string;
}

export interface ContactCardContact {
  name: string | null;
  company?: string | null;
  job_title?: string | null;
  created_at: string;
  labels?: ContactCardLabel[];
}

export interface ContactCardProps {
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

function initials(name: string | null): string {
  if (!name) return "?";
  return name
    .split(" ")
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
}

function shortDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

/**
 * The row used throughout INAI's contact lists: gold accent bar, initials avatar,
 * name / company / title, up to two labels, and a scan date. Supports a bulk-select
 * checkbox.
 */
export function ContactCard({
  contact,
  onPress,
  selectable = false,
  selected = false,
  onSelect,
}: ContactCardProps) {
  const labels = contact.labels ?? [];
  const className = ["inai-contact-card", selected ? "inai-contact-card--selected" : ""]
    .filter(Boolean)
    .join(" ");

  return (
    <div className={className} onClick={selectable ? onSelect : onPress} role="button">
      <span className="inai-contact-card__accent" aria-hidden="true" />

      <div className="inai-contact-card__avatar">{initials(contact.name)}</div>

      <div className="inai-contact-card__info">
        <div className="inai-contact-card__name">{contact.name ?? "Unknown"}</div>
        {contact.company && <div className="inai-contact-card__company">{contact.company}</div>}
        {contact.job_title && <div className="inai-contact-card__title">{contact.job_title}</div>}

        {labels.length > 0 && (
          <div className="inai-contact-card__labels">
            {labels.slice(0, 2).map((l) => (
              <LabelChip key={l.id} label={l.name} colour={l.colour} size="sm" />
            ))}
            {labels.length > 2 && (
              <span className="inai-contact-card__more">+{labels.length - 2}</span>
            )}
          </div>
        )}
      </div>

      <div className="inai-contact-card__right">
        <span className="inai-contact-card__date">{shortDate(contact.created_at)}</span>
        {selectable && (
          <span
            className={[
              "inai-contact-card__checkbox",
              selected ? "inai-contact-card__checkbox--selected" : "",
            ]
              .filter(Boolean)
              .join(" ")}
          >
            {selected ? "✓" : ""}
          </span>
        )}
      </div>
    </div>
  );
}
