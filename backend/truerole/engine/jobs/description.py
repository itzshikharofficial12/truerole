"""Turns a job board's HTML description into simple structured text. Owner: Dev 1.

Output is plain text, never HTML, with one block per line: "## " starts a heading, "- " a list item,
anything else is a paragraph. The web app renders exactly those three.
"""

import re
from html.parser import HTMLParser

_BLOCKS = {"p", "div", "ul", "ol", "li", "br", "tr", "section", "h1", "h2", "h3", "h4", "h5", "h6"}
_HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_BOLD = {"strong", "b"}
_HIDDEN = {"script", "style"}
_TYPED_BULLET = re.compile(r"^[•●▪◦·*–-]\s+")
_MAX_HEADING = 90


class _Blocks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []
        self._text = ""
        self._plain = False  # the block holds words that are not bold
        self._bold = self._hidden = self._items = 0
        self._heading = False

    def _flush(self) -> None:
        text = " ".join(self._text.split())
        heading = self._heading or (not self._plain and not text.endswith((".", ",")))
        self._text, self._plain = "", False
        bullet = _TYPED_BULLET.match(text)
        if not re.search(r"\w", text):
            return
        if self._items or bullet:
            self.lines.append("- " + (text[bullet.end() :] if bullet else text))
        elif heading and len(text) <= _MAX_HEADING:
            self.lines.append("## " + text.rstrip(": "))
        elif self.lines and self.lines[-1][0] not in "#-" and text[0].islower():
            self.lines[-1] += " " + text  # some boards put each visual line in its own block
        else:
            self.lines.append(text)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in _BLOCKS:
            self._flush()
        self._heading = self._heading or tag in _HEADINGS
        self._bold += tag in _BOLD
        self._hidden += tag in _HIDDEN
        self._items += tag == "li"

    def handle_endtag(self, tag: str) -> None:
        if tag in _BLOCKS:
            self._flush()
        if tag in _HEADINGS:
            self._heading = False
        self._bold = max(0, self._bold - (tag in _BOLD))
        self._hidden = max(0, self._hidden - (tag in _HIDDEN))
        self._items = max(0, self._items - (tag == "li"))

    def handle_data(self, data: str) -> None:
        if self._hidden:
            return
        self._text += data
        if not self._bold and re.search(r"\w", data):
            self._plain = True


def structured_text(markup: str) -> str:
    parser = _Blocks()
    parser.feed(markup)
    parser.close()
    parser._flush()
    return "\n".join(parser.lines)
