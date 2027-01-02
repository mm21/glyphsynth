from dataclasses import replace

from pyprojkit import (
    DocsWorkflowConfig,
    GitHubConfig,
    PreflightWorkflowConfig,
    ProjectConfig,
    PythonVersions,
    ReleaseWorkflowConfig,
    RequiresPython,
    SphinxConfig,
    TestConfig,
    create_recommended_tools,
)

config = ProjectConfig(
    packages="glyphsynth",
    description="Pythonic vector graphics synthesis toolkit",
    requires_python=RequiresPython((3, 12)),
    pinned_python=PythonVersions(3, (12, 14)),
    tools=replace(
        create_recommended_tools(),
        # tests write to fixed paths in test/__out__
        test=replace(TestConfig.create_recommended(), parallel_safe=False),
        sphinx=SphinxConfig.create_recommended(),
    ),
    typed=True,
    python_version_file=True,
    uv_build_backend=True,
    github=GitHubConfig(
        repo="mm21/glyphsynth",
        # rsvg-convert, used by tests
        apt_packages=("librsvg2-bin",),
        preflight_workflow=PreflightWorkflowConfig(),
        release_workflow=ReleaseWorkflowConfig(),
        docs_workflow=DocsWorkflowConfig(),
    ),
    process_readme=True,
)
