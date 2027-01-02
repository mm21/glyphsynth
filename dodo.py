from pathlib import Path

import pyprojkit
from doit.task import Task

__all__ = [
    # pyprojkit-all-start
    "task_sync",
    "task_init",
    "task_format",
    "task_analysis",
    "task_examples",
    "task_doc",
    "task_test",
    "task_badges",
    "task_preflight",
    "task_publish",
    "task_release",
    # pyprojkit-all-end
    "task_logo",
]

# pyprojkit-tasks-start
factory = pyprojkit.TaskFactory()
task_sync = factory.create_sync_task()
task_init = factory.create_init_task()
task_format = factory.create_format_task()
task_analysis = factory.create_analysis_task()
task_examples = factory.create_examples_task()
task_doc = factory.create_doc_task()
task_test = factory.create_test_task()
task_badges = factory.create_badges_task()
task_preflight = factory.create_preflight_task()
task_publish = factory.create_publish_task()
task_release = factory.create_release_task()
# pyprojkit-tasks-end

ASSETS_PATH = Path("assets")
LOGO_HEIGHT = 300


def task_logo() -> Task:
    logo_light_path = ASSETS_PATH / "logo-light.svg"
    logo_dark_path = ASSETS_PATH / "logo-dark.svg"

    def run():
        from glyphsynth import GlyphParams
        from glyphsynth.lib.logo import GlyphSynthLogo

        dark_params = GlyphParams(color="white")

        logo_light = GlyphSynthLogo()
        logo_dark = GlyphSynthLogo(params=dark_params)

        width = LOGO_HEIGHT * (logo_light.width / logo_light.height)
        height = LOGO_HEIGHT
        size = (f"{width}px", f"{height}px")

        logo_light.export_svg(logo_light_path, size=size)
        logo_dark.export_svg(logo_dark_path, size=size)

    return Task(
        "logo",
        actions=[run],
        targets=[logo_light_path, logo_dark_path],
        file_dep=["src/glyphsynth/lib/logo.py"],
        clean=True,
    )
