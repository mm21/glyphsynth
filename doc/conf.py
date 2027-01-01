"""
Configuration file for the Sphinx documentation builder.

See: https://www.sphinx-doc.org/en/master/usage/configuration.html
"""

import tomllib
from pathlib import Path

from pydantic import BaseModel

ROOT_PATH = Path(__file__).resolve().parents[1]

# -- Project information -------------------------------------------------------

project = "GlyphSynth"
copyright = "2024, mm21"
author = "mm21"
release = tomllib.loads((ROOT_PATH / "pyproject.toml").read_text())["project"][
    "version"
]

# -- General configuration -----------------------------------------------------

# pyprojkit-general-start
default_role = "any"
toc_object_entries_show_parents = "hide"
# pyprojkit-general-end

extensions = [
    # pyprojkit-extensions-start
    "myst_parser",
    "pyprojkit.sphinx",
    "sphinx.ext.githubpages",
    "sphinx.ext.intersphinx",
    "sphinx_better_fieldlist",
    "sphinx_copybutton",
    # pyprojkit-extensions-end
]

myst_enable_extensions = [
    # pyprojkit-myst-extensions-start
    "attrs_inline",
    "colon_fence",
    "fieldlist",
    # pyprojkit-myst-extensions-end
    # images of examples with a width
    "html_image",
]

# included in other pages
exclude_patterns = ["_motivation.md"]

# pyprojkit-autodoc2-start
autodoc2_packages = [
    "../src/glyphsynth",
]
autodoc2_render_plugin = "pyprojkit.sphinx.MystRenderer"
autodoc2_output_dir = "api"
autodoc2_index_template = None
autodoc2_skip_module_regexes = [r".*\._.*"]
autodoc2_hidden_objects = ["dunder", "private"]
autodoc2_class_inheritance = True
autodoc2_docstrings = "all"
# pyprojkit-autodoc2-end

# leave out members inherited from pydantic models
autodoc2_hidden_regexes = [
    rf"glyphsynth\..*\.{name}" for name in dir(BaseModel) if not name.startswith("_")
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "pydantic": ("https://pydantic.dev/docs/validation/latest", None),
    "svgwrite": ("https://svgwrite.readthedocs.io/en/latest", None),
}

# -- Options for HTML output ---------------------------------------------------

# pyprojkit-html-start
html_baseurl = "https://mm21.github.io/glyphsynth/"
html_theme = "furo"
html_title = f"{project} {release}"
html_static_path = ["_static"]
# pyprojkit-html-end
