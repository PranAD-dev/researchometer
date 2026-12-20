from app.services.context import clamp_context, window_around
from app.services.papers import extract_references
from app.services.sources import guess_title

SAMPLE = """Introduction
We build on prior work.

References
[1] A. Smith, "Deep nets for science", NeurIPS, 2019.
[2] B. Jones and C. Lee, "Attention is all you need", 2017, arXiv:1706.03762.
"""


def test_clamp_context_trims_long_text():
    long = "x" * 5000
    out = clamp_context(long, max_chars=100)
    assert len(out) <= 110
    assert "…" in out


def test_window_around_centres_on_term():
    text = "a b c TARGET d e f"
    out = window_around(text, "TARGET", radius=3)
    assert "TARGET" in out


def test_extract_references_splits_numbered_entries():
    refs = extract_references(SAMPLE)
    assert len(refs) == 2
    assert any("Attention is all you need" in r for r in refs)
    assert all(not r.startswith("[") for r in refs)


def test_guess_title_from_quotes():
    assert guess_title('A. Smith, "Deep nets for science", 2019') == "Deep nets for science"
