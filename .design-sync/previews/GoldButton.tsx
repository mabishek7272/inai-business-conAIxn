import React from "react";
import { GoldButton } from "inai-design-system";

export const Primary = () => <GoldButton label="Save Contact" onPress={() => {}} />;

export const Outline = () => (
  <GoldButton label="Edit Profile" variant="outline" onPress={() => {}} />
);

export const Destructive = () => (
  <GoldButton label="Delete Contact" variant="destructive" onPress={() => {}} />
);

export const Ghost = () => <GoldButton label="Cancel" variant="ghost" onPress={() => {}} />;

export const Loading = () => <GoldButton label="Saving…" loading onPress={() => {}} />;

export const FullWidth = () => (
  <div style={{ width: 320 }}>
    <GoldButton label="Continue" fullWidth onPress={() => {}} />
  </div>
);
