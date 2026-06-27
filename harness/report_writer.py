import json
from pathlib import Path


class ReportWriter:
    def __init__(self, run_dir: str):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)

    def write_json(self, name: str, data):
        path = self.run_dir / name
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def write_eval_markdown(self, eval_result, patch_stats=""):
        path = self.run_dir / "eval.md"

        fence_start = "```text"
        fence_end = "```"

        lines = [
            "# Evaluation Report",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Passed | {eval_result['passed']} |",
            f"| Test Command | `{eval_result['test_command']}` |",
            f"| Return Code | {eval_result['return_code']} |",
            f"| Duration | {eval_result['duration_sec']} sec |",
            "",
            "## Stdout",
            "",
            fence_start,
            eval_result.get("stdout", ""),
            fence_end,
            "",
            "## Stderr",
            "",
            fence_start,
            eval_result.get("stderr", ""),
            fence_end,
            "",
            "## Patch Stats",
            "",
            fence_start,
            patch_stats,
            fence_end,
            "",
        ]

        path.write_text("\n".join(lines), encoding="utf-8")

    def write_final_report(self, task_id, trace, eval_result, failure_result, patch_stats=""):
        path = self.run_dir / "final_report.md"

        status = "Success" if eval_result["passed"] else "Failed"

        fence_start = "```text"
        fence_end = "```"

        lines = [
            "# Agent Harness Run Report",
            "",
            "## Task",
            "",
            str(task_id),
            "",
            "## Final Result",
            "",
            status,
            "",
            "## Evaluation",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Passed | {eval_result['passed']} |",
            f"| Test Command | `{eval_result['test_command']}` |",
            f"| Return Code | {eval_result['return_code']} |",
            f"| Agent Steps | {len(trace)} |",
            f"| Duration | {eval_result['duration_sec']} sec |",
            "",
            "## Patch Stats",
            "",
            fence_start,
            patch_stats,
            fence_end,
            "",
            "## Failure Analysis",
            "",
            "| Field | Value |",
            "|---|---|",
            f"| Failure Type | {failure_result['failure_type']} |",
            f"| Reason | {failure_result['reason']} |",
            "",
            "## Trace Summary",
            "",
            "| Step | Action | Success |",
            "|---|---|---|",
        ]

        for s in trace:
            lines.append(f"| {s['step']} | {s['action']} | {s['success']} |")

        path.write_text("\n".join(lines), encoding="utf-8")