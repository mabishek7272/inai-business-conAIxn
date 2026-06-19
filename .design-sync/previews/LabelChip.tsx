import React from "react";
import { LabelChip } from "inai-design-system";

export const Unselected = () => <LabelChip label="Investor" onPress={() => {}} />;

export const Selected = () => <LabelChip label="Hot Lead" selected onPress={() => {}} />;

export const Coloured = () => (
  <div style={{ display: "flex", flexWrap: "wrap" }}>
    <LabelChip label="CEO" colour="#D4AF37" selected />
    <LabelChip label="Engineering" colour="#2ECC71" />
    <LabelChip label="Follow Up" colour="#E74C3C" />
    <LabelChip label="VC" colour="#B22222" selected />
  </div>
);

export const Small = () => (
  <div style={{ display: "flex" }}>
    <LabelChip label="New" size="sm" colour="#D4AF37" selected />
    <LabelChip label="Tech" size="sm" colour="#2ECC71" />
  </div>
);
