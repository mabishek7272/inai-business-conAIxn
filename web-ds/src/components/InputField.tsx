import React, { useState } from "react";
import { Eye, EyeOff } from "lucide-react";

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

/**
 * The INAI text input: uppercase label, dark filled field, gold focus ring, and
 * an optional password reveal toggle. Errors recolour the border and add a message.
 */
export function InputField({
  label,
  error,
  hint,
  isPassword = false,
  placeholder,
  value,
  onChangeText,
}: InputFieldProps) {
  const [focused, setFocused] = useState(false);
  const [show, setShow] = useState(false);

  const wrapClass = [
    "inai-field__wrap",
    focused ? "inai-field__wrap--focused" : "",
    error ? "inai-field__wrap--error" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="inai-field">
      {label && <label className="inai-field__label">{label}</label>}
      <div className={wrapClass}>
        <input
          className="inai-field__input"
          type={isPassword && !show ? "password" : "text"}
          placeholder={placeholder}
          value={value}
          onChange={(e) => onChangeText?.(e.target.value)}
          onFocus={() => setFocused(true)}
          onBlur={() => setFocused(false)}
        />
        {isPassword && (
          <button
            type="button"
            className="inai-field__eye"
            onClick={() => setShow((s) => !s)}
            aria-label={show ? "Hide password" : "Show password"}
          >
            {show ? <EyeOff size={18} /> : <Eye size={18} />}
          </button>
        )}
      </div>
      {error && <div className="inai-field__error">{error}</div>}
      {hint && !error && <div className="inai-field__hint">{hint}</div>}
    </div>
  );
}
