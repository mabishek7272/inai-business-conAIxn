import * as React from 'react';

/**
 * InputField — from inai-design-system@1.0.0.
 */
export interface InputFieldProps {
  /** Field label, rendered uppercase above the input. */
  label?: string;
  /** Error message — turns the border red and shows the text below. */
  error?: string;
  /** Helper text shown below the input when there is no error. */
  hint?: string;
  /** Render a password input with a show/hide toggle. */
  isPassword?: boolean;
  /** Placeholder text. */
  placeholder?: string;
  /** Controlled value. */
  value?: string;
  /** Change handler (receives the raw string value). */
  onChangeText?: (value: string) => void;
}

export declare const InputField: React.ComponentType<InputFieldProps>;
