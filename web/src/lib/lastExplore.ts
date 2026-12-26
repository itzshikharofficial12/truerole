const KEY = "last-explore";

// Storage can be blocked by the browser. Losing the place in a list is not worth an error.
export function rememberExplore(path: string): void {
  try {
    sessionStorage.setItem(KEY, path);
  } catch {}
}

export function lastExplore(): string | null {
  try {
    return sessionStorage.getItem(KEY);
  } catch {
    return null;
  }
}
