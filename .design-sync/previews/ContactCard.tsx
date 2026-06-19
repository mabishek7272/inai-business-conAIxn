import React from "react";
import { ContactCard } from "inai-design-system";

const base = {
  name: "Priya Nair",
  company: "Nuralx",
  job_title: "Co-Founder & CEO",
  created_at: "2026-06-12T10:00:00Z",
};

export const Default = () => (
  <div style={{ width: 380 }}>
    <ContactCard contact={base} onPress={() => {}} />
  </div>
);

export const WithLabels = () => (
  <div style={{ width: 380 }}>
    <ContactCard
      contact={{
        ...base,
        labels: [
          { id: "1", name: "Founder", colour: "#D4AF37" },
          { id: "2", name: "Hot Lead", colour: "#E74C3C" },
          { id: "3", name: "VC Intro", colour: "#2ECC71" },
        ],
      }}
      onPress={() => {}}
    />
  </div>
);

export const Selected = () => (
  <div style={{ width: 380 }}>
    <ContactCard
      contact={{
        name: "Marcus Lee",
        company: "Vertex Capital",
        job_title: "Partner",
        created_at: "2026-06-10T10:00:00Z",
        labels: [{ id: "1", name: "Investor", colour: "#D4AF37" }],
      }}
      selectable
      selected
      onSelect={() => {}}
    />
  </div>
);
