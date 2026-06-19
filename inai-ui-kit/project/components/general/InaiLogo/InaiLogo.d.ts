import * as React from 'react';

/**
 * InaiLogo — from inai-design-system@1.0.0.
 */
export interface InaiLogoProps {
  /** Wordmark size. */
  size?: "sm" | "md" | "lg";
  /** Show the "BUILD CONNECTION" tagline beside the mark. */
  showTagline?: boolean;
}

export declare const InaiLogo: React.ComponentType<InaiLogoProps>;
