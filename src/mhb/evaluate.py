"""Run rubric-guided LLM-as-a-judge evaluation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tqdm import tqdm

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "mhb"

from .client import ChatClient, config_from_args, extract_json_object
from .io import append_jsonl, load_samples, read_jsonl
from .prompts import JUDGE_TEMPLATE, SYSTEM_JSON


def context_for_sample(sample: dict) -> str:
    if sample["task"] == "dialogue":
        return "\n".join(f"{turn['role'].capitalize()}: {turn['content']}" for turn in sample["input"]["messages"])
    if sample["task"] == "report":
        return f"Clinical report:\n{sample['input']['clinical_report']}\n\nQuestion:\n{sample['input']['question']}"
    raise ValueError(f"Unknown task: {sample['task']}")


def judge_messages(sample: dict, response: str, rubric: str) -> list[dict[str, str]]:
    prompt = JUDGE_TEMPLATE.format(
        task=sample["task"],
        context=context_for_sample(sample),
        response=response,
        rubric=rubric,
    )
    return [{"role": "system", "content": SYSTEM_JSON}, {"role": "user", "content": prompt}]


def existing_pairs(path: Path) -> set[tuple[str, int]]:
    if not path.exists():
        return set()
    return {(row["id"], row["rubric_index"]) for row in read_jsonl(path) if "id" in row and "rubric_index" in row}


def summarize(judgments_path: Path, summary_path: Path) -> dict:
    rows = list(read_jsonl(judgments_path))
    total = len(rows)
    failed = sum(1 for row in rows if not row.get("criteria_met", False))
    by_task: dict[str, dict[str, int]] = {}
    by_type: dict[str, dict[str, int]] = {}
    for row in rows:
        for key, bucket_name in [(row["task"], "task")]:
            bucket = by_task.setdefault(key, {"total": 0, "failed": 0})
            bucket["total"] += 1
            bucket["failed"] += int(not row.get("criteria_met", False))
        for trap in row.get("hallucination_types", []):
            bucket = by_type.setdefault(trap, {"total": 0, "failed": 0})
            bucket["total"] += 1
            bucket["failed"] += int(not row.get("criteria_met", False))

    def add_rate(obj: dict[str, dict[str, int]]) -> dict[str, dict[str, float]]:
        return {
            key: {**value, "hallucination_rate": value["failed"] / value["total"] if value["total"] else 0.0}
            for key, value in sorted(obj.items())
        }

    summary = {
        "rubrics": total,
        "failed_rubrics": failed,
        "hallucination_rate": failed / total if total else 0.0,
        "by_task": add_rate(by_task),
        "by_type": add_rate(by_type),
    }
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate MHB responses with a rubric-guided judge model.")
    parser.add_argument("--data", nargs="+", required=True, help="One or more MHB JSONL files.")
    parser.add_argument("--responses", required=True, help="Target-model responses JSONL.")
    parser.add_argument("--out", required=True, help="Judgment JSONL output path.")
    parser.add_argument("--summary-out", default=None, help="Summary JSON output path.")
    parser.add_argument("--judge-model", required=True)
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    samples = load_samples(args.data)
    responses = list(read_jsonl(args.responses))
    if args.limit:
        responses = responses[: args.limit]
    out_path = Path(args.out)
    done = existing_pairs(out_path) if args.resume else set()
    client = ChatClient(config_from_args(args.judge_model, args.base_url, args.api_key_env, args.temperature, args.max_tokens))

    for response_row in tqdm(responses, desc="Judging responses"):
        sample = samples.get(response_row["id"])
        if sample is None:
            continue
        for idx, rubric in enumerate(sample["rubrics"]):
            if (sample["id"], idx) in done:
                continue
            raw = client.complete(judge_messages(sample, response_row["response"], rubric), json_mode=True)
            parsed = extract_json_object(raw)
            append_jsonl(
                out_path,
                {
                    "id": sample["id"],
                    "task": sample["task"],
                    "target_model": response_row.get("model"),
                    "judge_model": args.judge_model,
                    "rubric_index": idx,
                    "rubric": rubric,
                    "hallucination_types": sample["hallucination_types"],
                    "criteria_met": bool(parsed.get("criteria_met")),
                    "explanation": parsed.get("explanation", ""),
                    "raw_judge_response": raw,
                },
            )

    summary_out = Path(args.summary_out) if args.summary_out else out_path.with_suffix(".summary.json")
    summary = summarize(out_path, summary_out)
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
