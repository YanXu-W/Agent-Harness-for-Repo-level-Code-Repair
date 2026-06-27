import json
from pathlib import Path
from datetime import datetime


class TraceLogger:
    def __init__(self, run_dir: str, task_id: str, model_name: str):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.task_id = task_id
        self.model_name = model_name
        self.steps = []

    def log_step(
        self,
        step: int,
        action: str,
        action_input: str,
        observation: str,
        success: bool,
        duration_sec: float,
        thought_summary: str = "",
    ):
        record = {
            "task_id": self.task_id,
            "step": step,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "model": self.model_name,
            "thought_summary": thought_summary,
            "action": action,
            "action_input": action_input,
            "observation": observation[:4000],
            "success": success,
            "duration_sec": duration_sec,
        }

        self.steps.append(record)
        self.save_json()
        self.save_markdown()

    def save_json(self):
        path = self.run_dir / "trace.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.steps, f, ensure_ascii=False, indent=2)

    def save_markdown(self):
        path = self.run_dir / "trace.md"

        lines = [f"# Agent Trace: {self.task_id}\n"]

        for s in self.steps:
            lines.append(f"## Step {s['step']}: {s['action']}")
            lines.append(f"- Success: {s['success']}")
            lines.append(f"- Duration: {s['duration_sec']} sec")
            lines.append(f"- Thought Summary: {s['thought_summary']}\n")
            lines.append("### Action Input")
            lines.append(f"```text\n{s['action_input']}\n```")
            lines.append("### Observation")
            lines.append(f"```text\n{s['observation']}\n```")

        path.write_text("\n\n".join(lines), encoding="utf-8")