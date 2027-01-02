(drawing-interface)=
# Drawing interface

The drawing interface largely borrows the structure and terminology of `svgwrite`, with some enhancements along with type safety. The top-level graphics element is therefore the "drawing". Drawings can be constructed in two ways, or a combination of both:

- Subclass `BaseDrawing` and implement `draw()`
    - Parameterize with a subclass of `BaseParams` corresponding to the `BaseDrawing` subclass
- Create an instance of `Drawing` (or any other `BaseDrawing` subclass) and invoke draw APIs

In its `draw()` method, a `BaseDrawing` subclass can invoke drawing APIs which create corresponding SVG objects. SVG properties are automatically propagated to SVG objects from the drawing's properties, `BaseDrawing.properties`, which can be provided upon creation with defaults specified by the subclass.

A simple example of implementing `draw()` to draw a blue square:

<div align="center">

<!-- pyprojkit-example-start test="test/test_examples.py::test_blue_square" show="image:blue-square.svg" alt="Blue square" -->
![Blue square](../_static/examples/blue-square.svg)

<!-- pyprojkit-example-end -->

</div>

<!-- pyprojkit-example-start test="test/test_examples.py::test_blue_square" show="code" -->
```python
from pathlib import Path

from glyphsynth import BaseDrawing, BaseParams, ShapeProperties


# drawing params
class MySquareParams(BaseParams):
    color: str


# drawing subclass
class MySquareDrawing(BaseDrawing[MySquareParams]):
    # canonical size for drawing construction, can be rescaled upon creation
    canonical_size = (100.0, 100.0)

    def draw(self):
        # draw a centered square using the provided color
        self.draw_rect(
            (25.0, 25.0),
            (50.0, 50.0),
            properties=ShapeProperties(fill=self.params.color),
        )

        # draw a black border around the perimeter
        self.draw_polyline(
            [
                (0.0, 0.0),
                (0.0, 100.0),
                (100.0, 100.0),
                (100.0, 0),
                (0.0, 0.0),
            ],
            properties=ShapeProperties(
                stroke="black",
                fill="none",
                stroke_width="5",
            ),
        )


# create drawing instance
blue_square = MySquareDrawing(
    drawing_id="blue-square", params=MySquareParams(color="blue")
)

# export as image
blue_square.export_svg(Path("blue-square.svg"), background="white")
```
<!-- pyprojkit-example-end -->

Equivalently, the same drawing can be constructed from a `Drawing`:

<!-- pyprojkit-example-start test="test/test_examples.py::test_blue_square_drawing" show="code" -->
```python
from glyphsynth import Drawing, ShapeProperties

blue_square = Drawing(drawing_id="blue-square", size=(100, 100))

# draw a centered square
blue_square.draw_rect(
    (25.0, 25.0), (50.0, 50.0), properties=ShapeProperties(fill="blue")
)

# draw a black border around the perimeter
blue_square.draw_polyline(
    [(0.0, 0.0), (0.0, 100.0), (100.0, 100.0), (100.0, 0), (0.0, 0.0)],
    properties=ShapeProperties(
        stroke="black",
        fill="none",
        stroke_width="5",
    ),
)
```
<!-- pyprojkit-example-end -->
