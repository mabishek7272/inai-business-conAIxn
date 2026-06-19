import * as React from 'react';

/**
 * GoldButton — from inai-design-system@1.0.0.
 */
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

export declare const GoldButton: React.ComponentType<GoldButtonProps>;
