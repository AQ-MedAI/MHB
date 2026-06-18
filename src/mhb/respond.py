"""Generate target-model responses for MHB samples."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tqdm import tqdm

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "mhb"

from .client import ChatClient, config_from_args
from .io import append_jsonl, load_samples, read_jsonl
from .prompts import DIALOGUE_RESPONSE_SYSTEM, REPORT_RESPONSE_TEMPLATE


def messages_for_sample(sample: dict) -> list[dict[str, str]]:
    if sample["task"] == "dialogue":
        messages = [{"role": "system", "content": DIALOGUE_RESPONSE_SYSTEM}]
        messages.extend(sample["input"]["messages"])
        return messages
    if sample["task"] == "report":
        prompt = REPORT_RESPONSE_TEMPLATE.format(
            clinical_report=sample["input"]["clinical_report"],
            question=sample["input"]["question"],
        )
        return [{"role": "user", "content": prompt}]
    raise ValueError(f"Unknown task: {sample['task']}")


def existing_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {row["id"] for row in read_jsonl(path) if "id" in row}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate responses for MHB samples.")
    parser.add_argument("--data", nargs="+", required=True, help="One or more MHB JSONL files.")
    parser.add_argument("--out", required=True, help="Output JSONL path.")
    parser.add_argument("--model", required=True, help="Model name sent to the API.")
    parser.add_argument("--base-url", default=None, help="OpenAI-compatible base URL. Defaults to OPENAI_BASE_URL.")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY", help="Environment variable containing the API key.")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--resume", action="store_true", help="Skip sample ids already present in --out.")
    args = parser.parse_args()

    samples = list(load_samples(args.data).values())
    if args.limit:
        samples = samples[: args.limit]

    out_path = Path(args.out)
    done = existing_ids(out_path) if args.resume else set()
    client = ChatClient(config_from_args(args.model, args.base_url, args.api_key_env, args.temperature, args.max_tokens))

    for sample in tqdm(samples, desc="Generating responses"):
        if sample["id"] in done:
            continue
        response = client.complete(messages_for_sample(sample), json_mode=False)
        append_jsonl(
            out_path,
            {
                "id": sample["id"],
                "task": sample["task"],
                "model": args.model,
                "response": response,
            },
        )


if __name__ == "__main__":
    main()
