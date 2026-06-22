from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean


REQUIRED_COLUMNS = {
    "timestamp",
    "provider",
    "model",
    "status_code",
    "latency_ms",
    "input_tokens",
    "output_tokens",
    "usd_cost",
}


@dataclass(frozen=True)
class GroupSummary:
    group: str
    calls: int
    error_rate: float
    avg_latency_ms: float
    input_tokens: int
    output_tokens: int
    usd_cost: float


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
        return list(reader)


def summarize(rows: list[dict[str, str]], group_by: str = "provider") -> list[GroupSummary]:
    buckets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        buckets[row[group_by]].append(row)

    summaries: list[GroupSummary] = []
    for group, items in sorted(buckets.items()):
        calls = len(items)
        errors = sum(1 for item in items if int(item["status_code"]) >= 400)
        summaries.append(
            GroupSummary(
                group=group,
                calls=calls,
                error_rate=errors / calls if calls else 0.0,
                avg_latency_ms=mean(float(item["latency_ms"]) for item in items),
                input_tokens=sum(int(item["input_tokens"]) for item in items),
                output_tokens=sum(int(item["output_tokens"]) for item in items),
                usd_cost=sum(float(item["usd_cost"]) for item in items),
            )
        )
    return summaries


def render_table(summaries: list[GroupSummary]) -> str:
    lines = [
        "group,calls,error_rate,avg_latency_ms,input_tokens,output_tokens,usd_cost",
    ]
    for item in summaries:
        lines.append(
            f"{item.group},{item.calls},{item.error_rate:.2%},"
            f"{item.avg_latency_ms:.1f},{item.input_tokens},"
            f"{item.output_tokens},{item.usd_cost:.4f}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze API usage CSV logs.")
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--group-by", choices=["provider", "model"], default="provider")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    summaries = summarize(load_rows(args.csv_path), args.group_by)
    if args.json:
        print(json.dumps([asdict(item) for item in summaries], indent=2, sort_keys=True))
    else:
        print(render_table(summaries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
