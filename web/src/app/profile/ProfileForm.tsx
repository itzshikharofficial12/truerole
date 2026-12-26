"use client";

import { useState, type FormEvent } from "react";

import { EndpointPanel } from "@/components/EndpointPanel";

const SECTIONS = [
  {
    title: "Education",
    fields: [
      { name: "grad_year", label: "Graduation year", type: "number" },
      { name: "degree", label: "Degree", type: "text" },
      { name: "branch", label: "Branch", type: "text" },
    ],
  },
  {
    title: "Skills and roles",
    fields: [
      { name: "roles", label: "Roles you want", type: "text" },
      { name: "skills_have", label: "Skills you have", type: "text" },
      { name: "skills_want", label: "Skills you want", type: "text" },
    ],
  },
  {
    title: "Preferences",
    fields: [
      { name: "locations", label: "Preferred locations", type: "text" },
      { name: "min_stipend", label: "Minimum monthly stipend (INR)", type: "number" },
    ],
  },
];

export function ProfileForm() {
  const [tried, setTried] = useState(false);

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    setTried(true);
  }

  return (
    <>
      <EndpointPanel path="/me/profile" expects="Your saved profile" compact />
      <form className="stack" onSubmit={onSubmit}>
        {SECTIONS.map(({ title, fields }) => (
          <section key={title} className="card">
            <div className="card__head">
              <h2>{title}</h2>
            </div>
            <div className="fields">
              {fields.map(({ name, label, type }) => (
                <label key={name}>
                  {label}
                  <input name={name} type={type} min={type === "number" ? 0 : undefined} />
                </label>
              ))}
            </div>
          </section>
        ))}
        <fieldset className="card">
          <legend className="visually-hidden">Looking for</legend>
          <div className="card__head">
            <h2 aria-hidden="true">Looking for</h2>
          </div>
          <div className="ask">
            {["Internships", "Full-time", "Hackathons", "Remote roles"].map((option) => (
              <label key={option} className="check">
                <input type="checkbox" name="looking_for" value={option} />
                {option}
              </label>
            ))}
          </div>
        </fieldset>
        <div className="ask">
          <button type="submit" className="btn">
            Save profile
          </button>
          {tried && <p role="status">Nothing was saved. Saving a profile is not built yet.</p>}
        </div>
      </form>
    </>
  );
}
