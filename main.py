"""mkdocs-macros variables for the docs site."""

from pathlib import Path


def define_env(env):
    env.variables["nomad_version"] = (Path(env.project_dir) / ".nomad-version").read_text().strip()
