import pytest

from truerole.engine.jobs.description import structured_text


@pytest.mark.parametrize(
    ("markup", "expected"),
    [
        ("<h2><strong>About</strong></h2><p>We build.</p>", "## About\nWe build."),
        (
            "<p><strong>What You'll Do:</strong></p><ul><li><p>Ship</p></li></ul>",
            "## What You'll Do\n- Ship",
        ),
        ("<p><strong>Note</strong> read this</p>", "Note read this"),
        (
            "<div>We offer the most</div><div>complete service.</div>",
            "We offer the most complete service.",
        ),
        ("<div>• Python</div><div>- SQL</div>", "- Python\n- SQL"),
        ("<p>&nbsp;</p><p>Pay &amp; perks</p>", "Pay & perks"),
        ("Plain words", "Plain words"),
        ("", ""),
    ],
)
def test_structure_is_kept(markup, expected) -> None:
    assert structured_text(markup) == expected


def test_no_markup_or_script_survives() -> None:
    text = structured_text("<p onclick=x()>Hi</p><script>steal()</script><img src=x onerror=y>")
    assert text == "Hi"
