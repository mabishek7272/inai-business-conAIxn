import React from "react";
import { ScanButton } from "inai-design-system";

export const Default = () => (
  <div style={{ width: 320 }}>
    <ScanButton onPress={() => {}} />
  </div>
);

export const CustomLabel = () => (
  <div style={{ width: 320 }}>
    <ScanButton label="Scan Business Card" onPress={() => {}} />
  </div>
);
