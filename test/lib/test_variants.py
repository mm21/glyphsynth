from pathlib import Path

from glyphsynth import BaseVariantFactory

from ..glyphs import BasicDrawing


class DefaultVariantFactory(BaseVariantFactory[BasicDrawing]):
    """
    Factory which doesn't override any parameters.
    """


def test_default_params():
    """
    Get a single variant with default parameters.
    """
    (drawing,) = DefaultVariantFactory().get_variants()
    assert isinstance(drawing, BasicDrawing)
    assert drawing.params == BasicDrawing.get_params_cls()()

    paths = {spec.path for spec in DefaultVariantFactory()}
    assert paths == {
        Path("variants") / name for name in ("all", "harrays", "varrays", "matrix")
    }
