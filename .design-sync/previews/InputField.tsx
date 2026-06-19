import React from "react";
import { InputField } from "inai-design-system";

export const Default = () => (
  <div style={{ width: 320 }}>
    <InputField label="Full Name" placeholder="Jane Doe" />
  </div>
);

export const Password = () => (
  <div style={{ width: 320 }}>
    <InputField label="Password" placeholder="••••••••" isPassword />
  </div>
);

export const WithError = () => (
  <div style={{ width: 320 }}>
    <InputField label="Email" placeholder="you@company.com" error="Enter a valid work email" />
  </div>
);

export const WithHint = () => (
  <div style={{ width: 320 }}>
    <InputField label="Company" placeholder="Acme Inc." hint="Used to enrich the contact" />
  </div>
);
