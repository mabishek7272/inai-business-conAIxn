import * as React from 'react';

/**
 * ScanButton — from inai-design-system@1.0.0.
 */
export interface ScanButtonProps {
  /** Click handler — opens the card scanner. */
  onPress?: () => void;
  /** Stretch to the full width of the container. */
  fullWidth?: boolean;
  /** Button text. Defaults to "Scan Card". */
  label?: string;
}

export declare const ScanButton: React.ComponentType<ScanButtonProps>;
