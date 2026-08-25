"""
This file provides:

- Path settings for global config file & relative directories
- Version numbering
- Protocols for the core components of reponav.
  By the magic of protocols & duck typing, you can pretty much ignore them,
  unless you want the static type checking.
"""

__version__ = "0.1.0"

import os
from pathlib import Path
from typing import Any, Protocol

import dotenv

from reponav.utils.log import logger

package_dir = Path(__file__).resolve().parent

global_config_dir = Path(os.getenv("REPONAV_CONFIG_DIR") or os.getenv("REPONAV_GLOBAL_CONFIG_DIR") or "~/.config/reponav")
global_config_dir = global_config_dir.expanduser()
global_config_file = Path(global_config_dir) / ".env"

if global_config_file.exists():
    dotenv.load_dotenv(dotenv_path=global_config_file)


# === Protocols ===
# You can ignore them unless you want static type checking.


class Model(Protocol):
    """Protocol for language models."""

    config: Any
    cost: float
    n_calls: int

    def query(self, messages: list[dict[str, str]], **kwargs) -> dict: ...

    def get_template_vars(self) -> dict[str, Any]: ...


class Environment(Protocol):
    """Protocol for execution environments."""

    config: Any

    def execute(self, command: str, cwd: str = "") -> dict[str, str]: ...

    def get_template_vars(self) -> dict[str, Any]: ...


class Agent(Protocol):
    """Protocol for agents."""

    model: Model
    env: Environment
    messages: list[dict[str, str]]
    config: Any

    def run(self, task: str, **kwargs) -> tuple[str, str]: ...


__all__ = [
    "Agent",
    "Model",
    "Environment",
    "package_dir",
    "__version__",
    "global_config_file",
    "global_config_dir",
    "logger",
]
