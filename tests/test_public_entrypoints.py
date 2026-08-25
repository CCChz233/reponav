from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace


def test_public_package_imports() -> None:
    import reponav.run_locbench  # noqa: F401
    from reponav.tools.code_search import CodeSearchTool  # noqa: F401
    from reponav.tools.list_symbols import ListSymbolsTool  # noqa: F401
    from reponav.tools.reponav_search import RepoNavSearchTool  # noqa: F401


def test_paper_named_configs_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    bundled_root = root / "src" / "reponav" / "config" / "locbench"
    for source_config in sorted((root / "configs").glob("*.yaml")):
        bundled_config = bundled_root / source_config.name
        assert bundled_config.exists()
        assert bundled_config.read_text(encoding="utf-8") == source_config.read_text(encoding="utf-8")


def test_cli_config_resolution_falls_back_to_bundled_configs() -> None:
    from reponav.run_locbench import _resolve_public_path

    path = Path(_resolve_public_path(Path("/missing/source/root"), "configs/locbench_reponav.yaml"))
    assert path.name == "locbench_reponav.yaml"
    assert path.exists()


def test_reponav_hybrid_score_uses_paper_alpha() -> None:
    from reponav.tools.reponav_search.tool import RepoNavSearchTool

    tool = RepoNavSearchTool.__new__(RepoNavSearchTool)
    tool.config = SimpleNamespace(aggregation="hybrid", aggregation_alpha=0.5)

    assert tool._aggregate_score([1.0, 0.5, 0.25]) == 0.5 * 1.0 + 0.5 * ((1.0 + 0.5 + 0.25) / 3)


def test_reponav_tree_output_uses_paper_block_names() -> None:
    from reponav.tools.reponav_search.tool import RepoNavSearchTool

    tool = RepoNavSearchTool.__new__(RepoNavSearchTool)
    results = [{"path": "src/example.py", "score": 1.0, "evidence_count": 2}]
    auto_skeleton = {
        "enabled": True,
        "files": [
            {
                "path": "src/example.py",
                "expanded": True,
                "anchors_entities": [
                    {
                        "entity_id": "src/example.py:handle",
                        "name": "handle",
                        "preview": "handle(function)[L10-L20]",
                    }
                ],
                "context_glimpse_lines": ["def sibling(...):"],
                "coverage_candidates": ["src/example.py:handle", "src/example.py:sibling"],
                "call_graph": {},
                "reverse_graph": {"handle": ["caller"]},
            }
        ],
        "cross_file_deps": {},
        "reverse_cross_file_deps": {},
    }

    output = tool._format_results_tree_v2("handle request", results, auto_skeleton=auto_skeleton)

    assert "[CANDIDATE_TARGETS]" in output
    assert "[COVERAGE_CANDIDATES]" not in output
    assert "invoked-by <- caller" in output
