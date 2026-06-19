import React from "react";

export interface InaiLogoProps {
  /** Wordmark size. */
  size?: "sm" | "md" | "lg";
  /** Show the "BUILD CONNECTION" tagline beside the mark. */
  showTagline?: boolean;
}

/**
 * The INAI gold wordmark. Use `lg` for splash/auth screens, `sm` inline in headers.
 */
export function InaiLogo({ size = "md", showTagline = false }: InaiLogoProps) {
  return (
    <div className={`inai-logo inai-logo--${size}`}>
      <span className="inai-logo__mark">INAI</span>
      {showTagline && <span className="inai-logo__tag">BUILD CONNECTION</span>}
    </div>
  );
}
