import Link from "next/link";

interface Props {
  page: number;
  size: number;
  total: number;
  /** Give one: a link per page (shareable, works with Back) or a click handler. */
  hrefFor?: (page: number) => string;
  onPick?: (page: number) => void;
}

/** First, last, and the pages around the current one. null marks a gap. */
function visiblePages(page: number, pages: number): (number | null)[] {
  const wanted = [1, page - 1, page, page + 1, pages].filter((n) => n >= 1 && n <= pages);
  const shown = [...new Set(wanted)].sort((a, b) => a - b);
  return shown.flatMap((n, i) => (i > 0 && n - shown[i - 1] > 1 ? [null, n] : [n]));
}

export function Pager({ page, size, total, hrefFor, onPick }: Props) {
  const pages = Math.ceil(total / size);
  if (pages <= 1) return null;

  const step = (target: number, text: string, label?: string) => {
    const current = target === page && !label ? "page" : undefined;
    if (target < 1 || target > pages) {
      return (
        <span className="pager__off" aria-hidden="true">
          {text}
        </span>
      );
    }
    return hrefFor ? (
      <Link href={hrefFor(target)} aria-label={label ?? `Page ${text}`} aria-current={current}>
        {text}
      </Link>
    ) : (
      <button
        type="button"
        onClick={() => onPick?.(target)}
        aria-label={label ?? `Page ${text}`}
        aria-current={current}
      >
        {text}
      </button>
    );
  };

  const from = (page - 1) * size + 1;
  const format = (n: number) => n.toLocaleString("en-IN");
  return (
    <nav className="pager" aria-label="Pages">
      <p className="muted">
        {format(from)} to {format(Math.min(page * size, total))} of {format(total)}
      </p>
      <ul>
        <li>{step(page - 1, "Previous", "Previous page")}</li>
        {visiblePages(page, pages).map((n, i) => (
          <li key={n ?? `gap-${i}`} className="pager__number">
            {n === null ? <span className="pager__off">…</span> : step(n, String(n))}
          </li>
        ))}
        <li>{step(page + 1, "Next", "Next page")}</li>
      </ul>
    </nav>
  );
}
