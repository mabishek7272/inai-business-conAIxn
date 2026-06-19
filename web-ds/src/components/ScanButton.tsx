import React from "react";
import { Camera } from "lucide-react";

export interface ScanButtonProps {
  /** Click handler — opens the card scanner. */
  onPress?: () => void;
  /** Stretch to the full width of the container. */
  fullWidth?: boolean;
  /** Button text. Defaults to "Scan Card". */
  label?: string;
}

/**
 * The hero action of the app: a gold, shimmering button that launches the
 * business-card scanner. There is only one per screen.
 */
export function ScanButton({ onPress, fullWidth = true, label = "Scan Card" }: ScanButtonProps) {
  const style = fullWidth ? undefined : ({ width: "auto" } as React.CSSProperties);
  return (
    <button type="button" className="inai-scan" style={style} onClick={onPress}>
      <span className="inai-scan__shimmer" aria-hidden="true" />
      <Camera size={22} color="var(--inai-bg-primary)" />
      <span className="inai-scan__label">{label}</span>
    </button>
  );
}
