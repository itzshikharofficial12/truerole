"use client";

import { EndpointPanel } from "@/components/EndpointPanel";

export function TrackerPanel() {
  return <EndpointPanel path="/me/applications" expects="Your applications" compact />;
}
