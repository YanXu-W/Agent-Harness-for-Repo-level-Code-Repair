import json
import subprocess
from pathlib import Path

import streamlit as st


st.set_page_config(
    page_title="Agent Harness Demo",
    page_icon="🤖",
    layout="wide",
)


TASKS = {
    "task_01_single_file_bug": "Single-file bug repair",
    "task_02_multi_file_feature": "Multi-file feature addition",
    "task_03_test_driven_fix": "Test-driven repair",
}


def read_text(path: Path, default: str = "File not found."):
    if path.exists():
        return path.read_text(encoding="utf-8")
    return default


def read_json(path: Path):
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def run_agent(task_name: str, model_name: str):
    command = [
        "python",
        "run_demo.py",
        "--task",
        task_name,
        "--model",
        model_name,
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        shell=True,
        timeout=600,
    )

    return result


st.title("🤖 Agent Harness for Repo-level Code Repair")

st.markdown(
    """
This demo shows a lightweight **Agent Harness** that wraps a DeepSeek model for repo-level code repair.

The model generates commands, while the harness handles:

- permission-controlled command execution
- observation feedback
- trajectory logging
- pytest-based evaluation
- failure analysis
- final report generation
"""
)

st.divider()

with st.sidebar:
    st.header("Demo Control")

    task_name = st.selectbox(
        "Select a task",
        list(TASKS.keys()),
        format_func=lambda x: f"{x} — {TASKS[x]}",
    )

    model_name = st.text_input(
        "Model",
        value="deepseek/deepseek-chat",
    )

    show_mode = st.radio(
        "Mode",
        ["Show existing run", "Run agent now"],
    )

    run_button = st.button("Run / Load Demo", type="primary")


task_dir = Path("tasks") / task_name
run_dir = Path("runs") / task_name
task_yaml = task_dir / "task.yaml"

st.subheader("1. Task Overview")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### Task Type")
    st.info(TASKS[task_name])

with col2:
    st.markdown("### Task Config")
    st.code(read_text(task_yaml), language="yaml")


if run_button:
    if show_mode == "Run agent now":
        with st.spinner("Running agent... This may take a while."):
            result = run_agent(task_name, model_name)

        if result.returncode == 0:
            st.success("Agent run finished.")
        else:
            st.error("Agent run failed.")
            st.code(result.stderr or result.stdout)

    else:
        st.success("Loaded existing run results.")


st.divider()

st.subheader("2. Evaluation Result")

eval_json = read_json(run_dir / "eval.json")
failure_json = read_json(run_dir / "failure_analysis.json")

if eval_json:
    m1, m2, m3, m4 = st.columns(4)

    passed = eval_json.get("passed", False)
    return_code = eval_json.get("return_code", "N/A")
    duration = eval_json.get("duration_sec", "N/A")
    test_command = eval_json.get("test_command", "N/A")

    m1.metric("Passed", str(passed))
    m2.metric("Return Code", str(return_code))
    m3.metric("Duration", f"{duration}s")
    m4.metric("Test Command", test_command)

    if passed:
        st.success("Final evaluation passed.")
    else:
        st.error("Final evaluation failed.")
else:
    st.warning("No eval.json found. Run the demo first.")


if failure_json:
    st.markdown("### Failure Analysis")
    st.json(failure_json)


st.divider()

st.subheader("3. Agent Trace")

trace_md = read_text(run_dir / "trace.md", default="No trace.md found.")
with st.expander("View trace.md", expanded=True):
    st.markdown(trace_md)


st.divider()

st.subheader("4. Final Report")

final_report = read_text(run_dir / "final_report.md", default="No final_report.md found.")
with st.expander("View final_report.md", expanded=True):
    st.markdown(final_report)


st.divider()

st.subheader("5. Raw Evaluation Output")

eval_md = read_text(run_dir / "eval.md", default="No eval.md found.")
with st.expander("View eval.md"):
    st.markdown(eval_md)