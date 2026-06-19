import * as React from 'react';

/**
 * LabelChip — from inai-design-system@1.0.0.
 */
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

export declare const LabelChip: React.ComponentType<LabelChipProps>;
