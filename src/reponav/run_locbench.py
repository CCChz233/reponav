"""Paper-facing LocBench entrypoint for RepoNav.

This wrapper exposes the setting names used in the paper and forwards to the
implementation runner with explicit config paths.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from reponav import _run_locbench_impl


_SETTING_DEFAULTS = {
    "bash": {
        "mode": "bash",
        "method": "bash",
        "agent_config": "configs/locbench_bash.yaml",
        "tool_config": "",
        "output_dir": "bash",
    },
    "snippet_search": {
        "mode": "snippet_search",
        "method": "snippet_search",
        "agent_config": "configs/locbench_snippet_search.yaml",
        "tool_config": "configs/snippet_search_backend.yaml",
        "output_dir": "snippet_search",
    },
    "snippet_listsym": {
        "mode": "snippet_listsym",
        "method": "snippet_listsym",
        "agent_config": "configs/locbench_snippet_listsym.yaml",
        "tool_config": "configs/snippet_search_backend.yaml",
        "output_dir": "snippet_listsym",
    },
    "reponav": {
        "mode": "reponav",
        "method": "reponav",
        "agent_config": "configs/locbench_reponav.yaml",
        "tool_config": "configs/reponav_search_backend.yaml",
        "output_dir": "reponav",
    },
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _bundled_config_path(value: str) -> Path | None:
    path = Path(value)
    if not path.parts or path.parts[0] != "configs":
        return None
    return Path(__file__).resolve().parent / "config" / "locbench" / Path(*path.parts[1:])


def _resolve_public_path(root: Path, value: str) -> str:
    source_path = root / value
    if source_path.exists():
        return str(source_path.resolve())
    bundled_path = _bundled_config_path(value)
    if bundled_path is not None and bundled_path.exists():
        return str(bundled_path.resolve())
    return str(source_path.resolve())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run LocBench with paper-facing RepoNav setting names.")
    parser.add_argument(
        "--setting",
        choices=sorted(_SETTING_DEFAULTS),
        required=True,
        help="Evaluation setting: bash, snippet_search, snippet_listsym, or reponav.",
    )
    known, remaining = parser.parse_known_args(argv)

    root = _repo_root()
    defaults = _SETTING_DEFAULTS[known.setting]

    forwarded = [
        "--config-dir",
        _resolve_public_path(root, "configs"),
        "--mode",
        defaults["mode"],
        "--method",
        defaults["method"],
        "--agent-config",
        _resolve_public_path(root, defaults["agent_config"]),
        "--output-dir",
        defaults["output_dir"],
    ]
    if defaults["tool_config"]:
        forwarded.extend(["--tool-config", _resolve_public_path(root, defaults["tool_config"])])

    # User-provided arguments are appended last so they can override defaults.
    _run_locbench_impl.main(forwarded + remaining)


if __name__ == "__main__":
    main()
