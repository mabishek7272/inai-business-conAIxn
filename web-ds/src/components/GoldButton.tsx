import React from "react";

export interface GoldButtonProps {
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

/**
 * The primary INAI call-to-action. Solid gold (`primary`) for the main action on
 * a screen; `outline`/`destructive`/`ghost` for secondary and dangerous actions.
 */
export function GoldButton({
  label,
  onPress,
  loading = false,
  disabled = false,
  variant = "primary",
  fullWidth = false,
}: GoldButtonProps) {
  const className = [
    "inai-btn",
    `inai-btn--${variant}`,
    fullWidth ? "inai-btn--full" : "",
    disabled || loading ? "inai-btn--disabled" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button
      type="button"
      className={className}
      onClick={onPress}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
    >
      {loading ? <span className="inai-btn__spinner" aria-label="Loading" /> : label}
    </button>
  );
}
