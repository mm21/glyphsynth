(importing-svgs)=
# Importing SVGs

An existing SVG can be loaded using `load_svg()`, available on drawings and groups. It accepts a file path or SVG markup (`str` or `bytes`). The outermost `<svg>` element is stripped and its contents are placed in a group, so the whole image can be manipulated together:

<!-- pyprojkit-example-start test="test/test_examples.py::test_load_svg" show="code stdout" -->
```python
from pathlib import Path

from glyphsynth import Drawing

drawing = Drawing(size=(200, 200))

logo = drawing.load_svg(Path("logo.svg"))

# the returned group supports the usual transform and presentation APIs
logo.scale(0.5).rotate(45, center=(50, 50)).translate(20, 20)

# metadata from the original <svg>
print(logo.size, logo.original_viewbox)
```

```text
(190.9090909090909, 300.0) (0.0, 0.0, 70.0, 110.0)
```
<!-- pyprojkit-example-end -->

The group is positioned so the SVG's `viewBox` origin is at `(0, 0)`, and scaled to its `width`/`height` if both are given and differ from the `viewBox` size. Presentation attributes on the outermost `<svg>`, such as `fill`, are kept on the group.

Note the imported contents are not wrapped as individual GlyphSynth elements, and ids within the SVG are preserved as-is so may collide with other ids in the drawing. Only load SVGs from trusted sources.
