import argparse
from pathlib import Path

import yaml

from harness.agent_runner import AgentRunner
from harness.evaluator import TestBasedEvaluator
from harness.failure_analyzer import FailureAnalyzer
from harness.report_writer import ReportWriter


def load_task(task_name: str):
    task_dir = Path("tasks") / task_name
    task_config_path = task_dir / "task.yaml"

    with open(task_config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    return task_dir, config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--model", default="deepseek/deepseek-chat")
    args = parser.parse_args()

    task_dir, config = load_task(args.task)

    run_dir = Path("runs") / args.task
    run_dir.mkdir(parents=True, exist_ok=True)

    runner = AgentRunner(
        task_id=config["task_id"],
        task_description=config["description"],
        repo_path=config["repo_path"],
        run_dir=str(run_dir),
        model_name=args.model,
    )

    trace = runner.run(max_steps=config.get("max_steps", 20))

    evaluator = TestBasedEvaluator(
        repo_path=config["repo_path"],
        test_command=config["test_command"],
    )

    eval_result = evaluator.run_tests()
    patch_stats = evaluator.get_git_diff()

    analyzer = FailureAnalyzer()
    failure_result = analyzer.analyze(trace, eval_result, patch_stats)

    writer = ReportWriter(run_dir=str(run_dir))
    writer.write_json("eval.json", eval_result)
    writer.write_json("failure_analysis.json", failure_result)
    writer.write_eval_markdown(eval_result, patch_stats)
    writer.write_final_report(
        task_id=config["task_id"],
        trace=trace,
        eval_result=eval_result,
        failure_result=failure_result,
        patch_stats=patch_stats,
    )

    print(f"Demo finished. Reports saved to: {run_dir}")


if __name__ == "__main__":
    main()