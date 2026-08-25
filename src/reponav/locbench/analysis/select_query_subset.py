"""Select LocBench subsets using query-text heuristics."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from reponav.locbench.utils import load_jsonl

PROFILE_CHOICES = ("no_path_light", "abstractish", "strict_no_path")
DEFAULT_CATEGORY_ORDER = (
    "Security Vulnerability",
    "Performance Issue",
    "Feature Request",
    "Bug Report",
)

_PATH_RE = re.compile(r'(?:^|[\s`"\'(])(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+')
_FILE_EXT_RE = re.compile(
    r"\b[A-Za-z0-9_.-]+\.(py|js|ts|tsx|jsx|java|go|rs|cpp|cc|c|h|hpp|rb|php|scala|kt|swift|cs|yaml|yml|toml|json|md|rst)\b"
)
_LINE_REF_RE = re.compile(r"(?:#L\d+\b|line\s+\d+\b)", re.IGNORECASE)
_URL_RE = re.compile(r"https?://|www\.")
_STACK_RE = re.compile(r"Traceback|Exception|Error:|\bFile\s+.+line\s+\d+", re.IGNORECASE)
_CODE_FENCE_RE = re.compile(r"```")


@dataclass(frozen=True)
class QueryFeatures:
    has_path_like: bool
    has_url: bool
    has_stack_trace: bool
    has_code_fence: bool


def compute_query_features(problem_statement: str) -> QueryFeatures:
    text = problem_statement or ""
    has_path_like = bool(
        _PATH_RE.search(text)
        or _FILE_EXT_RE.search(text)
        or _LINE_REF_RE.search(text)
        or ("blob/" in text)
    )
    return QueryFeatures(
        has_path_like=has_path_like,
        has_url=bool(_URL_RE.search(text)),
        has_stack_trace=bool(_STACK_RE.search(text)),
        has_code_fence=bool(_CODE_FENCE_RE.search(text)),
    )


def matches_profile(features: QueryFeatures, profile: str) -> bool:
    if profile == "no_path_light":
        return not features.has_path_like
    if profile == "abstractish":
        return (not features.has_path_like) and (not features.has_stack_trace) and (not features.has_code_fence)
    if profile == "strict_no_path":
        return (
            (not features.has_path_like)
            and (not features.has_url)
            and (not features.has_stack_trace)
            and (not features.has_code_fence)
        )
    raise ValueError(f"Unsupported profile: {profile}")


def filter_records(records: list[dict[str, Any]], profile: str) -> list[dict[str, Any]]:
    filtered: list[dict[str, Any]] = []
    for record in records:
        features = compute_query_features(str(record.get("problem_statement") or ""))
        if matches_profile(features, profile):
            filtered.append(record)
    return filtered


def _sort_key(record: dict[str, Any]) -> tuple[int, int, str]:
    return (
        int(record.get("edit_functions_length") or 0),
        len(str(record.get("problem_statement") or "")),
        str(record.get("instance_id") or ""),
    )


def parse_quota(value: str) -> tuple[str, int]:
    if "=" not in value:
        raise ValueError(f"Quota must use CATEGORY=COUNT format: {value}")
    category, raw_count = value.split("=", 1)
    category = category.strip()
    if not category:
        raise ValueError(f"Quota category cannot be empty: {value}")
    count = int(raw_count.strip())
    if count < 0:
        raise ValueError(f"Quota count must be non-negative: {value}")
    return category, count


def select_diverse_records(
    records: list[dict[str, Any]],
    *,
    target_size: int | None,
    max_per_repo: int = 0,
    category_quotas: dict[str, int] | None = None,
) -> list[dict[str, Any]]:
    if target_size is not None and target_size <= 0:
        return []

    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    repo_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    sorted_records = sorted(records, key=_sort_key)

    def can_take(record: dict[str, Any]) -> bool:
        instance_id = str(record.get("instance_id") or "")
        repo = str(record.get("repo") or "")
        if not instance_id or instance_id in selected_ids:
            return False
        if max_per_repo > 0 and repo_counts[repo] >= max_per_repo:
            return False
        return True

    def take(record: dict[str, Any]) -> None:
        selected.append(record)
        selected_ids.add(str(record["instance_id"]))
        repo_counts[str(record.get("repo") or "")] += 1
        category_counts[str(record.get("category") or "")] += 1

    if category_quotas:
        category_order = [category for category in DEFAULT_CATEGORY_ORDER if category in category_quotas]
        category_order.extend(
            category for category in category_quotas if category not in category_order
        )
        for category in category_order:
            quota = category_quotas[category]
            if quota <= 0:
                continue
            for record in sorted_records:
                if str(record.get("category") or "") != category:
                    continue
                if not can_take(record):
                    continue
                take(record)
                if category_counts[category] >= quota:
                    break

    for record in sorted_records:
        if target_size is not None and len(selected) >= target_size:
            break
        if not can_take(record):
            continue
        take(record)

    if target_size is not None:
        return selected[:target_size]
    return selected


def _summarize_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    repo_counts = Counter(str(record.get("repo") or "") for record in records)
    category_counts = Counter(str(record.get("category") or "") for record in records)
    return {
        "count": len(records),
        "category_counts": dict(category_counts),
        "top_repos": repo_counts.most_common(15),
    }


def build_metadata(
    *,
    dataset_path: Path,
    profile: str,
    target_size: int | None,
    max_per_repo: int,
    category_quotas: dict[str, int],
    filtered: list[dict[str, Any]],
    selected: list[dict[str, Any]],
) -> dict[str, Any]:
    selected_preview = [
        {
            "instance_id": str(record.get("instance_id") or ""),
            "repo": str(record.get("repo") or ""),
            "category": str(record.get("category") or ""),
            "edit_functions_length": int(record.get("edit_functions_length") or 0),
            "title": str(record.get("problem_statement") or "").splitlines()[0][:200],
        }
        for record in selected
    ]
    return {
        "dataset_path": str(dataset_path.resolve()),
        "profile": profile,
        "target_size": target_size,
        "max_per_repo": max_per_repo,
        "category_quotas": category_quotas,
        "filtered_summary": _summarize_records(filtered),
        "selected_summary": _summarize_records(selected),
        "selected_instance_ids": [str(record.get("instance_id") or "") for record in selected],
        "selected_preview": selected_preview,
    }


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False))
            handle.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True, help="Path to LocBench JSONL dataset")
    parser.add_argument("--output", type=Path, required=True, help="Output JSONL path")
    parser.add_argument(
        "--profile",
        choices=PROFILE_CHOICES,
        default="abstractish",
        help="Query-text filter profile",
    )
    parser.add_argument("--target-size", type=int, default=None, help="Optional max number of records to keep")
    parser.add_argument(
        "--max-per-repo",
        type=int,
        default=0,
        help="Optional per-repo cap (0 disables repo capping)",
    )
    parser.add_argument(
        "--quota",
        action="append",
        default=[],
        help="Repeatable CATEGORY=COUNT quota. Applied before general fill.",
    )
    parser.add_argument(
        "--metadata-out",
        type=Path,
        default=None,
        help="Optional metadata JSON output path",
    )
    args = parser.parse_args(argv)

    records = load_jsonl(args.dataset)
    filtered = filter_records(records, args.profile)
    quotas = dict(parse_quota(item) for item in args.quota)
    selected = select_diverse_records(
        filtered,
        target_size=args.target_size,
        max_per_repo=args.max_per_repo,
        category_quotas=quotas,
    )
    write_jsonl(args.output, selected)

    metadata = build_metadata(
        dataset_path=args.dataset,
        profile=args.profile,
        target_size=args.target_size,
        max_per_repo=args.max_per_repo,
        category_quotas=quotas,
        filtered=filtered,
        selected=selected,
    )
    if args.metadata_out is not None:
        args.metadata_out.parent.mkdir(parents=True, exist_ok=True)
        args.metadata_out.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
