"""
Test export functionality, both programmatically and via the CLI.
"""

import importlib
import os
import runpy
import shutil
import subprocess
import sys
import sysconfig
from collections.abc import Generator
from pathlib import Path

from pytest import LogCaptureFixture, MonkeyPatch, fixture, mark, raises
from typer.testing import CliRunner

from glyphsynth import RASTER_SUPPORT, ExportSpec
from glyphsynth.cli import export as cli
from glyphsynth.drawing.export import export_drawings
from glyphsynth.drawing.graphics import _export

from .glyphs import BasicDrawing

__all__ = ["basic_spec", "basic_list", "invalid_spec"]

# objects to export by name, also exported by using this module itself
basic_spec = ExportSpec(BasicDrawing(drawing_id="spec"), Path("nested"))
basic_list = [BasicDrawing, BasicDrawing(drawing_id="instance"), lambda: basic_spec]
invalid_spec = 123

MODULE = __name__

_MY_DRAWINGS = """
from glyphsynth import Drawing

blue_square = Drawing(drawing_id="blue-square", size=(100, 100))
"""


@fixture
def module_path(tmp_path: Path, monkeypatch: MonkeyPatch) -> Generator[Path]:
    """
    Get folder from which modules can be imported.
    """
    importlib.invalidate_caches()
    modules = set(sys.modules)
    monkeypatch.syspath_prepend(tmp_path)
    yield tmp_path
    for name in set(sys.modules) - modules:
        del sys.modules[name]


def test_spec(tmp_path: Path):
    """
    Export to the path given by a spec, relative to the output path.
    """
    export_drawings(f"{MODULE}.basic_spec", tmp_path, svg=True)
    assert _get_files(tmp_path) == {"nested/spec.svg"}


def test_iterable(tmp_path: Path):
    """
    Export classes, instances, and callables from an iterable.
    """
    export_drawings(f"{MODULE}.basic_list", tmp_path, svg=True)
    assert _get_files(tmp_path) == {
        "BasicDrawing.svg",
        "instance.svg",
        "nested/spec.svg",
    }


def test_file(tmp_path: Path):
    """
    Export to a file, with format based on its suffix.
    """
    path = tmp_path / "drawing.svg"
    export_drawings("test.glyphs.BasicDrawing", path)
    assert _get_files(tmp_path) == {"drawing.svg"}
    assert 'class="BasicDrawing"' in path.read_text()


def test_invalid(tmp_path: Path, module_path: Path, caplog: LogCaptureFixture):
    (module_path / "no_all.py").touch()
    (module_path / "bad_all.py").write_text('__all__ = ["missing"]')

    with raises(ModuleNotFoundError, match="nonexistent_module"):
        export_drawings("nonexistent_module", tmp_path)
    assert "Failed to import object: nonexistent_module" in caplog.text

    with raises(AttributeError, match="Nonexistent"):
        export_drawings("test.glyphs.Nonexistent", tmp_path)
    assert "Failed to import object: test.glyphs.Nonexistent" in caplog.text

    with raises(Exception, match="Invalid drawing_spec: 123"):
        export_drawings(f"{MODULE}.invalid_spec", tmp_path)

    with raises(AssertionError, match="does not have attribute __all__"):
        export_drawings("no_all", tmp_path)

    with raises(AssertionError, match="Failed to import missing"):
        export_drawings("bad_all", tmp_path)


def test_raster_unsupported(tmp_path: Path, monkeypatch: MonkeyPatch):
    """
    Exit with a message if rasterizing isn't possible.
    """
    drawing = BasicDrawing()

    with monkeypatch.context() as context:
        context.setattr(_export, "RASTER_SUPPORT", False)
        with raises(SystemExit, match="only supported on Linux"):
            drawing.export_png(tmp_path)

    monkeypatch.setattr(_export, "RASTER_SUPPORT", True)
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with raises(SystemExit, match="Could not find path to rsvg-convert"):
        drawing.export_png(tmp_path)

    assert _get_files(tmp_path) == set()


def test_cli(tmp_path: Path):
    result = CliRunner().invoke(
        cli.app, ["test.glyphs.BasicDrawing", str(tmp_path), "--svg"]
    )
    assert result.exit_code == 0, result.output
    assert _get_files(tmp_path) == {"BasicDrawing.svg"}


@mark.skipif(not RASTER_SUPPORT, reason="Rasterizing only supported on Linux")
def test_cli_png(tmp_path: Path):
    result = CliRunner().invoke(
        cli.app,
        ["test.glyphs.BasicDrawing", str(tmp_path), "--png", "--output-modpath"],
    )
    assert result.exit_code == 0, result.output
    assert _get_files(tmp_path) == {"test/glyphs/BasicDrawing.png"}


@mark.filterwarnings("ignore:.*found in sys.modules:RuntimeWarning")
def test_cli_entry_points(tmp_path: Path, monkeypatch: MonkeyPatch):
    """
    Run the CLI as done by its script, and as a module.
    """
    args = ["glyphsynth-export", "test.glyphs.BasicDrawing"]
    monkeypatch.setattr(sys, "path", [*sys.path])

    monkeypatch.setattr(sys, "argv", [*args, str(tmp_path / "script"), "--svg"])
    with raises(SystemExit) as exc_info:
        cli.run()
    assert exc_info.value.code == 0

    monkeypatch.setattr(sys, "argv", [*args, str(tmp_path / "module"), "--svg"])
    with raises(SystemExit) as exc_info:
        runpy.run_module(cli.__name__, run_name="__main__")
    assert exc_info.value.code == 0

    assert _get_files(tmp_path) == {
        "script/BasicDrawing.svg",
        "module/BasicDrawing.svg",
    }


def test_cli_current_dir(module_path: Path, monkeypatch: MonkeyPatch):
    """
    Find a module in the current directory before those elsewhere.
    """
    other = module_path / "other"
    other.mkdir()
    (other / "my_drawings.py").touch()
    (module_path / "my_drawings.py").write_text(_MY_DRAWINGS)

    path = [p for p in sys.path if p != str(module_path)]
    monkeypatch.setattr(sys, "path", [str(other), *path])
    monkeypatch.setattr(
        sys, "argv", ["glyphsynth-export", "my_drawings.blue_square", "out", "--svg"]
    )
    monkeypatch.chdir(module_path)

    with raises(SystemExit) as exc_info:
        cli.run()
    assert exc_info.value.code == 0
    assert sys.path[0] == str(module_path)
    assert _get_files(module_path / "out") == {"blue-square.svg"}


def test_script(tmp_path: Path):
    """
    Run the installed script from a directory containing the module to export.
    """
    (tmp_path / "my_drawings.py").write_text(_MY_DRAWINGS)

    result = _run_script(tmp_path, "my_drawings.blue_square")
    assert result.returncode == 0, result.stderr
    assert _get_files(tmp_path / "out") == {"blue-square.svg"}


def test_script_safe_path(tmp_path: Path):
    """
    Leave out the current directory if disabled by the user, like `python -m`.
    """
    (tmp_path / "my_drawings.py").write_text(_MY_DRAWINGS)

    result = _run_script(tmp_path, "my_drawings.blue_square", PYTHONSAFEPATH="1")
    assert result.returncode != 0
    assert "No module named 'my_drawings'" in result.stderr


def test_script_import_error(tmp_path: Path):
    """
    Show the error from a module which exists but fails to import something else.
    """
    (tmp_path / "my_drawings.py").write_text("import missing_dependency")

    result = _run_script(tmp_path, "my_drawings.blue_square")
    assert result.returncode != 0
    assert "No module named 'missing_dependency'" in result.stderr


@mark.parametrize(
    ("code", "message"),
    [
        ("import missing_dependency", "No module named 'missing_dependency'"),
        ("from pathlib import missing_name", "cannot import name 'missing_name'"),
    ],
)
def test_import_error_in_package(
    tmp_path: Path, module_path: Path, code: str, message: str
):
    """
    Raise the original error if a module within a package fails to import something,
    rather than one about the package not having the module.
    """
    package = module_path / "my_package"
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "drawings.py").write_text(code)

    with raises(ImportError, match=message):
        export_drawings("my_package.drawings", tmp_path / "out")


def _run_script(cwd: Path, fqcn: str, **env: str) -> subprocess.CompletedProcess[str]:
    # leave out variables which affect imports or force colors in the output
    base_env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("PYTHON") and k not in ("FORCE_COLOR", "GITHUB_ACTIONS")
    }
    return subprocess.run(
        [
            Path(sysconfig.get_path("scripts")) / "glyphsynth-export",
            fqcn,
            "out",
            "--svg",
        ],
        cwd=cwd,
        env=base_env | {"COLUMNS": "200"} | env,
        capture_output=True,
        text=True,
    )


def _get_files(path: Path) -> set[str]:
    return {p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file()}
