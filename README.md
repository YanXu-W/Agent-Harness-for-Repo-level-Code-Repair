# Agent Harness for Repo-level Code Repair

A lightweight **Agent Harness** for repo-level code repair, powered by DeepSeek.
This project demonstrates how a language model can be wrapped with a controllable execution system to inspect code, generate commands, run tests, modify files, record trajectories, evaluate results, and analyze failures.

The goal of this project is not to build the strongest coding agent, but to clearly demonstrate the core engineering components of an Agent Harness:

* model-driven command generation
* permission-controlled tool execution
* iterative observation feedback
* structured trajectory logging
* pytest-based automatic evaluation
* rule-based failure analysis
* reproducible coding task suite

---

## Motivation

Large language models cannot directly operate on a code repository by themselves.
They need an external **harness** to connect model outputs with real execution environments.

In this project, the DeepSeek model generates the next command, while the Agent Harness handles command cleaning, permission checking, shell execution, observation feedback, trajectory logging, test-based evaluation, and final report generation.

In short:

```text
Model generates actions.
Harness executes actions.
Evaluator verifies results.
Reports make the process auditable.
```

---

## Architecture

```text
Task YAML
   ↓
AgentRunner
   ↓
DeepSeek Model
   ↓
Command Cleaning
   ↓
Permission Layer
   ↓
Windows CMD / Shell Executor
   ↓
Observation
   ↓
Trace Logger
   ↓
Evaluator
   ↓
Failure Analyzer
   ↓
Final Report
```

The model does not directly execute tools.
It only generates the next command. The harness decides whether the command is safe, executes it, records the result, and sends the observation back to the model.

---

## Key Features

| Module                | Description                                                                                   |
| --------------------- | --------------------------------------------------------------------------------------------- |
| `DeepSeekModelClient` | Calls DeepSeek through LiteLLM                                                                |
| `AgentRunner`         | Controls the iterative agent loop                                                             |
| `CommandPermission`   | Blocks unsafe commands before execution                                                       |
| `TraceLogger`         | Records each action, command, observation, status, and duration                               |
| `TestBasedEvaluator`  | Runs pytest to verify whether the task is truly solved                                        |
| `FailureAnalyzer`     | Classifies failures such as test failure, unsafe command, syntax error, or no patch generated |
| `ReportWriter`        | Generates Markdown and JSON reports for each run                                              |

---

## Demo Tasks

This project includes three reproducible repo-level coding tasks.

| Task                         | Type                        | What It Tests                                               |
| ---------------------------- | --------------------------- | ----------------------------------------------------------- |
| `task_01_single_file_bug`    | Single-file bug repair      | Basic repair loop: inspect code, modify one file, run tests |
| `task_02_multi_file_feature` | Multi-file feature addition | Cross-file understanding and coordinated code changes       |
| `task_03_test_driven_fix`    | Test-driven repair          | Inferring hidden requirements from failing tests            |

---

## Quick Start

### 1. Create environment

```bash
conda create -n agent_harness python=3.11 -y
conda activate agent_harness
pip install -r requirements.txt
```

### 2. Set DeepSeek API key

For Windows CMD:

```cmd
set DEEPSEEK_API_KEY=your_deepseek_api_key
```

For PowerShell:

```powershell
$env:DEEPSEEK_API_KEY="your_deepseek_api_key"
```

### 3. Run a demo task

```cmd
python run_demo.py --task task_01_single_file_bug --model deepseek/deepseek-chat
```

After the run, reports will be generated under:

```text
runs/task_01_single_file_bug/
├── trace.json
├── trace.md
├── eval.json
├── eval.md
├── failure_analysis.json
└── final_report.md

```


---

## Web Demo

This project also provides a Streamlit-based web demo.

### Run the web demo

```bash
streamlit run app.py
```

This will start a browser-based interface where you can try the agent workflow interactively.

---

## Example Result

A successful run of `task_01_single_file_bug` should show:

```text
Final Result: Success
Passed: True
Failure Type: SUCCESS
```

The generated trace records the full interaction loop, including commands such as:

```text
dir
type test_calculator.py
type calculator.py
python -c "..."
pytest -q
FINAL
```

---

## Why This Project Matters

This project focuses on the harness layer around the model, not only the model itself.

It demonstrates how to transform a language model from a passive text generator into an executable software engineering agent through:

* controlled command execution
* structured feedback loop
* test-based verification
* trajectory-level observability
* failure-aware debugging

This matches the engineering challenges in building reliable AI agents and coding agents.

---

## Project Structure

```text
agent-harness-code-repair/
├── README.md
├── requirements.txt
├── run_demo.py
├── harness/
│   ├── model_client.py
│   ├── agent_runner.py
│   ├── permission.py
│   ├── trace_logger.py
│   ├── evaluator.py
│   ├── failure_analyzer.py
│   └── report_writer.py
├── tasks/
│   ├── task_01_single_file_bug/
│   ├── task_02_multi_file_feature/
│   └── task_03_test_driven_fix/
├── runs/
├── docs/
├── examples/
└── assets/
```

---

## Future Work

* Add Docker-based sandbox execution
* Add structured tool calling instead of command-only execution
* Support GitHub issue input
* Add SWE-bench Lite style task format
* Add richer context retrieval for larger repositories
* Add automatic comparison between different models
* Add web-based demo dashboard
