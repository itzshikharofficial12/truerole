"use client";

import { useState } from "react";

const CHOICES = ["Assessment", "Interview", "Offer", "Rejected", "No response"];

export function OutcomeChoices() {
  const [choice, setChoice] = useState<string | null>(null);
  return (
    <div className="card choices">
      {CHOICES.map((name) => (
        <button
          key={name}
          type="button"
          className="btn btn--quiet"
          aria-pressed={choice === name}
          onClick={() => setChoice(name)}
        >
          {name}
        </button>
      ))}
      {choice && (
        <p role="status">{choice} was not recorded. Signed reminder links are not built yet.</p>
      )}
    </div>
  );
}
