import * as React from 'react';

/**
 * Toast — from inai-design-system@1.0.0.
 */
export interface ToastProps {
  /** Message text. */
  message: string;
  /** Semantic style: green success, red error, gold info. */
  type?: "success" | "error" | "info";
}

export declare const Toast: React.ComponentType<ToastProps>;
