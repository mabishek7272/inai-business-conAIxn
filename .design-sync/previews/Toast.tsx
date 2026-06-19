import React from "react";
import { Toast } from "inai-design-system";

export const Success = () => <Toast message="Contact saved to your network" type="success" />;

export const Error = () => <Toast message="Couldn't reach the server" type="error" />;

export const Info = () => <Toast message="Enriching contact in the background…" type="info" />;
