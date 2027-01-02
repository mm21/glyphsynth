from pytest import raises

from glyphsynth import MatrixDrawing

from ..glyphs import BasicDrawing


def test_empty():
    """
    Create a matrix without any drawings.
    """
    matrix = MatrixDrawing.new([])
    assert matrix.size == (0.0, 0.0)
    assert matrix._nested_glyphs == []


def test_inconsistent_rows():
    with raises(AssertionError, match="Row lengths inconsistent"):
        MatrixDrawing.new([[BasicDrawing()], [BasicDrawing(), BasicDrawing()]])
