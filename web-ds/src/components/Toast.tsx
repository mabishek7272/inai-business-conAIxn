import React from "react";

export interface ToastProps {
  /** Message text. */
  message: string;
  /** Semantic style: green success, red error, gold info. */
  type?: "success" | "error" | "info";
}

/**
 * A transient status banner. In the app it animates in from the top and
 * auto-dismisses; here it renders its resting (visible) state.
 */
export function Toast({ message, type = "info" }: ToastProps) {
  return (
    <div className={`inai-toast inai-toast--${type}`} role="status">
      {message}
    </div>
  );
}
