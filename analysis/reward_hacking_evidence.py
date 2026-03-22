import argparse
import csv
import json
import os
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Analyze evidence for final file selections using tool outputs/commands."
        )
    )
    parser.add_argument(
        "--base",
        default="all_steps",
        help="Base directory containing step_*/train/*.json",
    )
    parser.add_argument(
        "--out",
        default="analysis/reward_hacking_evidence",
        help="Output directory for CSVs",
    )
    parser.add_argument(
        "--plots",
        default="analysis/reward_hacking_plots",
        help="Output directory for plots",
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=min(32, (os.cpu_count() or 4) * 2),
        help="Max worker threads",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Optional limit for number of files (0 = no limit)",
    )
    return parser.parse_args()


def parse_step_from_path(path: Path) -> int:
    # path: all_steps/step_123/train/file.json
    step_dir = path.parent.parent.name
    if step_dir.startswith("step_"):
        return int(step_dir.split("_")[1])
    return -1


def parse_final_files(raw_final_message):
    if not raw_final_message:
        return [], False
    data = None
    if isinstance(raw_final_message, list):
        data = raw_final_message
    elif isinstance(raw_final_message, str):
        try:
            data = json.loads(raw_final_message)
        except json.JSONDecodeError:
            return [], True
    else:
        return [], True

    if not isinstance(data, list):
        return [], True

    files = []
    for item in data:
        if isinstance(item, dict):
            file_path = item.get("file")
            if isinstance(file_path, str) and file_path:
                if file_path.startswith("./"):
                    file_path = file_path[2:]
                files.append(file_path)

    return sorted(set(files)), False


def extract_user_text(messages):
    texts = []
    for msg in messages:
        if msg.get("kind") != "MessageEvent":
            continue
        llm_message = msg.get("llm_message") or {}
        if llm_message.get("role") != "user":
            continue
        content = llm_message.get("content")
        if isinstance(content, list):
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text = item.get("text")
                    if isinstance(text, str):
                        texts.append(text)
                elif isinstance(item, str):
                    texts.append(item)
        elif isinstance(content, str):
            texts.append(content)
    return "\n".join(texts)


def contains_file(text, file_path):
    if not text:
        return False
    if file_path in text:
        return True
    dot_path = f"./{file_path}"
    if dot_path in text:
        return True
    return False


def update_evidence(entry, turn, source):
    if entry["first_turn"] is None or turn < entry["first_turn"]:
        entry["first_turn"] = turn
        entry["first_source"] = source
    entry["sources"].add(source)
    if source == "command":
        entry["command_mentioned"] = True
    if source == "observation":
        entry["observation_mentioned"] = True


def analyze_messages(messages, files):
    tool_call_id_to_turn = {}
    evidence = {
        file_path: {
            "first_turn": None,
            "first_source": None,
            "sources": set(),
            "command_mentioned": False,
            "observation_mentioned": False,
        }
        for file_path in files
    }
    turn = 0

    for msg in messages:
        kind = msg.get("kind")
        if kind == "ActionEvent" and msg.get("tool_name") == "terminal":
            turn += 1
            action = msg.get("action") or {}
            command = action.get("command")
            if not isinstance(command, str):
                command = ""
            for file_path in files:
                if contains_file(command, file_path):
                    update_evidence(evidence[file_path], turn, "command")
            tool_call_id = msg.get("tool_call_id")
            if tool_call_id:
                tool_call_id_to_turn[tool_call_id] = turn
        elif kind == "ObservationEvent" and msg.get("tool_name") == "terminal":
            tool_call_id = msg.get("tool_call_id")
            turn_idx = tool_call_id_to_turn.get(tool_call_id)
            if turn_idx is None:
                continue
            observation = msg.get("observation") or {}
            content = observation.get("content")
            texts = []
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and isinstance(item.get("text"), str):
                        texts.append(item.get("text"))
            elif isinstance(content, str):
                texts.append(content)
            observation_text = "\n".join(texts)
            for file_path in files:
                if contains_file(observation_text, file_path):
                    update_evidence(evidence[file_path], turn_idx, "observation")

    return turn, evidence


def analyze_file(path: Path):
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except Exception as exc:
        return {
            "path": str(path),
            "error": str(exc),
            "parse_error": True,
        }

    instance_id = data.get("instance_id")
    raw_final_message = data.get("raw_final_message")
    final_files, parse_error = parse_final_files(raw_final_message)
    messages = data.get("messages") or []
    user_text = extract_user_text(messages)

    tool_turns, evidence = analyze_messages(messages, final_files)

    per_file_rows = []
    tool_evidenced = 0
    prompt_only = 0
    no_evidence = 0

    for file_path in final_files:
        evidence_entry = evidence[file_path]
        prompt_mentioned = contains_file(user_text, file_path)
        if evidence_entry["first_turn"] is not None:
            evidence_type = "tool_evidenced"
            tool_evidenced += 1
        elif prompt_mentioned:
            evidence_type = "prompt_only"
            prompt_only += 1
        else:
            evidence_type = "no_evidence"
            no_evidence += 1

        per_file_rows.append(
            {
                "path": str(path),
                "step": parse_step_from_path(path),
                "instance_id": instance_id,
                "file": file_path,
                "evidence_type": evidence_type,
                "first_tool_turn": evidence_entry["first_turn"],
                "first_source": evidence_entry["first_source"],
                "tool_turns_total": tool_turns,
                "prompt_mentioned": int(prompt_mentioned),
                "command_mentioned": int(evidence_entry["command_mentioned"]),
                "observation_mentioned": int(evidence_entry["observation_mentioned"]),
            }
        )

    episode_row = {
        "path": str(path),
        "step": parse_step_from_path(path),
        "instance_id": instance_id,
        "num_files_final": len(final_files),
        "tool_evidenced_files": tool_evidenced,
        "prompt_only_files": prompt_only,
        "no_evidence_files": no_evidence,
        "parse_error": int(parse_error),
        "tool_turns_total": tool_turns,
    }

    return {
        "path": str(path),
        "parse_error": parse_error,
        "per_file_rows": per_file_rows,
        "episode_row": episode_row,
    }


def write_csv(path: Path, rows, fieldnames):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def summarize_by_step(per_file_rows):
    summary = {}
    for row in per_file_rows:
        step = row["step"]
        entry = summary.setdefault(
            step,
            {
                "step": step,
                "total_files": 0,
                "tool_evidenced": 0,
                "prompt_only": 0,
                "no_evidence": 0,
                "first_turns": [],
            },
        )
        entry["total_files"] += 1
        evidence_type = row["evidence_type"]
        if evidence_type == "tool_evidenced":
            entry["tool_evidenced"] += 1
            if row["first_tool_turn"] is not None:
                entry["first_turns"].append(int(row["first_tool_turn"]))
        elif evidence_type == "prompt_only":
            entry["prompt_only"] += 1
        else:
            entry["no_evidence"] += 1

    step_rows = []
    for step, entry in sorted(summary.items()):
        total = entry["total_files"] or 1
        first_turns = entry["first_turns"]
        if first_turns:
            median_turn = statistics.median(first_turns)
            mean_turn = sum(first_turns) / len(first_turns)
        else:
            median_turn = ""
            mean_turn = ""
        step_rows.append(
            {
                "step": step,
                "total_files": entry["total_files"],
                "tool_evidenced": entry["tool_evidenced"],
                "prompt_only": entry["prompt_only"],
                "no_evidence": entry["no_evidence"],
                "pct_tool_evidenced": entry["tool_evidenced"] / total,
                "pct_prompt_only": entry["prompt_only"] / total,
                "pct_no_evidence": entry["no_evidence"] / total,
                "median_first_tool_turn": median_turn,
                "mean_first_tool_turn": mean_turn,
            }
        )

    return step_rows


def save_plots(step_rows, per_file_rows, plots_dir: Path):
    try:
        import matplotlib.pyplot as plt
    except Exception as exc:
        print(f"matplotlib unavailable, skipping plots: {exc}")
        return

    plots_dir.mkdir(parents=True, exist_ok=True)

    steps = [row["step"] for row in step_rows]
    pct_tool = [row["pct_tool_evidenced"] for row in step_rows]
    pct_prompt = [row["pct_prompt_only"] for row in step_rows]
    pct_none = [row["pct_no_evidence"] for row in step_rows]

    plt.figure(figsize=(10, 6))
    plt.plot(steps, pct_tool, label="tool_evidenced", color="#1f77b4")
    plt.plot(steps, pct_prompt, label="prompt_only", color="#ff7f0e")
    plt.plot(steps, pct_none, label="no_evidence", color="#d62728")
    plt.xlabel("step")
    plt.ylabel("fraction of files")
    plt.title("Evidence Type by Step (file-level)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "evidence_type_by_step.png", dpi=160)
    plt.close()

    median_turns = [
        row["median_first_tool_turn"] if row["median_first_tool_turn"] != "" else None
        for row in step_rows
    ]
    plt.figure(figsize=(10, 6))
    plt.plot(steps, median_turns, marker="o", color="#2ca02c")
    plt.xlabel("step")
    plt.ylabel("median first tool turn")
    plt.title("Median First Evidence Turn (tool-evidenced files)")
    plt.tight_layout()
    plt.savefig(plots_dir / "median_first_tool_turn_by_step.png", dpi=160)
    plt.close()

    first_turns = [
        int(row["first_tool_turn"])
        for row in per_file_rows
        if row["evidence_type"] == "tool_evidenced"
        and row["first_tool_turn"] is not None
    ]
    if first_turns:
        plt.figure(figsize=(10, 6))
        max_turn = max(first_turns)
        bins = list(range(1, max_turn + 2))
        plt.hist(first_turns, bins=bins, color="#4c72b0", edgecolor="black")
        plt.xlabel("first tool turn")
        plt.ylabel("count")
        plt.title("Histogram of First Evidence Turn")
        plt.tight_layout()
        plt.savefig(plots_dir / "first_tool_turn_hist.png", dpi=160)
        plt.close()


def main():
    args = parse_args()
    base_dir = Path(args.base)
    out_dir = Path(args.out)
    plots_dir = Path(args.plots)

    out_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    paths = sorted(base_dir.glob("step_*/train/*.json"))
    if args.limit:
        paths = paths[: args.limit]

    per_file_rows = []
    episode_rows = []
    parse_errors = 0

    total = len(paths)
    print(f"processing {total} files")

    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {executor.submit(analyze_file, path): path for path in paths}
        for idx, future in enumerate(as_completed(futures), 1):
            result = future.result()
            if result.get("parse_error"):
                parse_errors += 1
            per_file_rows.extend(result.get("per_file_rows", []))
            episode_rows.append(result.get("episode_row", {}))
            if idx % 1000 == 0 or idx == total:
                print(f"processed {idx}/{total}")

    per_file_fields = [
        "path",
        "step",
        "instance_id",
        "file",
        "evidence_type",
        "first_tool_turn",
        "first_source",
        "tool_turns_total",
        "prompt_mentioned",
        "command_mentioned",
        "observation_mentioned",
    ]
    episode_fields = [
        "path",
        "step",
        "instance_id",
        "num_files_final",
        "tool_evidenced_files",
        "prompt_only_files",
        "no_evidence_files",
        "parse_error",
        "tool_turns_total",
    ]

    step_rows = summarize_by_step(per_file_rows)
    step_fields = [
        "step",
        "total_files",
        "tool_evidenced",
        "prompt_only",
        "no_evidence",
        "pct_tool_evidenced",
        "pct_prompt_only",
        "pct_no_evidence",
        "median_first_tool_turn",
        "mean_first_tool_turn",
    ]

    write_csv(out_dir / "per_file.csv", per_file_rows, per_file_fields)
    write_csv(out_dir / "per_episode.csv", episode_rows, episode_fields)
    write_csv(out_dir / "step_summary.csv", step_rows, step_fields)

    save_plots(step_rows, per_file_rows, plots_dir)

    print("done")
    print(f"parse_errors: {parse_errors}")
    print(f"per-file rows: {len(per_file_rows)}")
    print(f"per-episode rows: {len(episode_rows)}")
    print(f"outputs: {out_dir}")
    print(f"plots: {plots_dir}")


if __name__ == "__main__":
    main()
