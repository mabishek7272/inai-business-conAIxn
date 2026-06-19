import React from "react";

export interface LabelChipProps {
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

/**
 * A pill-shaped tag used to categorise contacts. Tinted when unselected, solid
 * when selected; the accent colour is driven by `colour`.
 */
export function LabelChip({
  label,
  selected = false,
  onPress,
  colour,
  size = "md",
}: LabelChipProps) {
  const className = [
    "inai-chip",
    size === "sm" ? "inai-chip--sm" : "",
    selected ? "inai-chip--selected" : "",
  ]
    .filter(Boolean)
    .join(" ");

  const style = colour
    ? ({ ["--inai-chip-color" as string]: colour } as React.CSSProperties)
    : undefined;

  return (
    <button type="button" className={className} style={style} onClick={onPress}>
      {label}
    </button>
  );
}
