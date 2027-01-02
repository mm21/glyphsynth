from pathlib import Path

from glyphsynth.lib import PaddingDrawing

from ..conftest import write_drawing
from ..glyphs import ParentDrawing


def test_padding(output_dir: Path):
    glyph_inner = ParentDrawing()
    drawing = PaddingDrawing.new(glyph_inner)

    write_drawing(output_dir, drawing)


def test_padding_sides():
    """
    Set padding per side, with others defaulting to zero.
    """
    inner = ParentDrawing()
    drawing = PaddingDrawing.new(inner, padding={"top": 10, "left": 20})

    assert drawing.size == (inner.width + 20, inner.height + 10)
    insert = drawing._svg.elements[-1]
    assert (insert["x"], insert["y"]) == (20, 10)
