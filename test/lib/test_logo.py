from glyphsynth import GlyphParams
from glyphsynth.lib.alphabets.latin.runic import G, S
from glyphsynth.lib.logo import GlyphSynthLogo


def test_logo():
    logo = GlyphSynthLogo(params=GlyphParams(color="white"))

    g, s = logo._nested_glyphs
    assert isinstance(g, G)
    assert isinstance(s, S)
    assert g.properties.stroke == s.properties.stroke == "white"

    # S is half the size, with the same stroke width relative to the logo
    assert g.size == logo.size
    assert s.height < g.height
    assert s.params.stroke_pct == logo.params.stroke_pct * 2
