/** Renders the "## heading", "- item" and paragraph lines made by engine/jobs/description.py. */
export function Description({ text }: { text: string }) {
  const blocks: { kind: "heading" | "list" | "text"; lines: string[] }[] = [];
  for (const line of text.split("\n").filter(Boolean)) {
    if (line.startsWith("## ")) {
      blocks.push({ kind: "heading", lines: [line.slice(3)] });
    } else if (line.startsWith("- ")) {
      const last = blocks.at(-1);
      if (last?.kind === "list") last.lines.push(line.slice(2));
      else blocks.push({ kind: "list", lines: [line.slice(2)] });
    } else {
      blocks.push({ kind: "text", lines: [line] });
    }
  }

  return (
    <div className="prose">
      {blocks.map(({ kind, lines }, i) => {
        if (kind === "heading") return <h2 key={i}>{lines[0]}</h2>;
        if (kind === "text") return <p key={i}>{lines[0]}</p>;
        return (
          <ul key={i}>
            {lines.map((line, n) => (
              <li key={n}>{line}</li>
            ))}
          </ul>
        );
      })}
    </div>
  );
}
