from pytest import approx

from glyphsynth import UNIT, Glyph, GlyphParams


def test_empty():
    """
    Create a glyph without drawing anything.
    """
    glyph = Glyph()
    assert glyph._nested_glyphs == []
    assert glyph._svg.elements == [glyph._svg.defs]


def test_aspect_ratio():
    """
    Scale the longer side to one unit.
    """
    tall = Glyph(params=GlyphParams(aspect_ratio=(1, 2)))
    assert tall.nominal_size == approx((UNIT / 2, UNIT))

    wide = Glyph(params=GlyphParams(aspect_ratio=(2, 1)))
    assert wide.nominal_size == approx((UNIT, UNIT / 2))


def test_anchors():
    """
    Get anchors with and without an offset for the stroke width.
    """
    glyph = Glyph(params=GlyphParams(stroke_pct=10))
    width, height = glyph.size

    assert glyph.border.left_top == (0, 0)
    assert glyph.border.right_bot == (width, height)
    assert glyph.inset.left_top == (5, 5)
    assert glyph.inset.right_bot == (width - 5, height - 5)
