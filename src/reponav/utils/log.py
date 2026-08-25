import logging
from pathlib import Path

try:
    from rich.logging import RichHandler
except ImportError:  # pragma: no cover - fallback for minimal smoke-test environments
    RichHandler = None


def _setup_root_logger() -> None:
    logger = logging.getLogger("reponav")
    logger.setLevel(logging.DEBUG)
    if RichHandler is None:
        _handler = logging.StreamHandler()
    else:
        _handler = RichHandler(
            show_path=False,
            show_time=False,
            show_level=False,
            markup=True,
        )
    _formatter = logging.Formatter("%(name)s: %(levelname)s: %(message)s")
    _handler.setFormatter(_formatter)
    logger.addHandler(_handler)


def add_file_handler(path: Path | str, level: int = logging.DEBUG, *, print_path: bool = True) -> None:
    logger = logging.getLogger("reponav")
    handler = logging.FileHandler(path)
    handler.setLevel(level)
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    if print_path:
        print(f"Logging to '{path}'")


_setup_root_logger()
logger = logging.getLogger("reponav")


__all__ = ["logger"]
