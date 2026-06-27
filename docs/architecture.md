# Architecture

This document explains the architecture of the Agent Harness for repo-level code repair.

---

## 1. High-level Overview

The system wraps a language model with a controllable execution loop.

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
Shell Execution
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
It only generates the next command. The harness is responsible for command validation, execution, logging, evaluation, and reporting.

---

## 2. Core Components

### 2.1 AgentRunner

`AgentRunner` is the core control loop.

It is responsible for:

* building the initial prompt
* calling the model
* cleaning model-generated commands
* checking command safety
* executing commands
* recording traces
* feeding observations back to the model
* stopping when the model outputs `FINAL`

The loop follows this pattern:

```text
messages → model → command → permission check → execution → observation → messages
```

---

### 2.2 DeepSeekModelClient

`DeepSeekModelClient` is a lightweight model wrapper.

It receives a message history and returns the model output.

The model is expected to output one command at a time, such as:

```cmd
dir
type calculator.py
pytest -q
```

---

### 2.3 CommandPermission

`CommandPermission` controls which commands are allowed.

Allowed examples:

```cmd
dir
type calculator.py
pytest -q
python -c "..."
git diff
```

Blocked examples:

```cmd
rm -rf
del /s
rmdir /s
curl
wget
powershell
```

This prevents the agent from executing dangerous commands.

---

### 2.4 Shell Executor

The shell executor runs commands inside the task repository.

For example, when the task repository is:

```text
tasks/task_01_single_file_bug/repo
```

the command:

```cmd
type calculator.py
```

is executed inside that directory.

The command output is returned to the model as an observation.

---

### 2.5 TraceLogger

`TraceLogger` records each step of the agent loop.

Each step includes:

* step number
* action type
* command
* observation
* success status
* duration
* model name

This makes the agent behavior auditable and debuggable.

---

### 2.6 TestBasedEvaluator

`TestBasedEvaluator` runs the task's test command after the agent stops.

For example:

```cmd
pytest -q
```

The evaluator determines whether the task is truly solved.

This avoids relying on the model's own claim that the task is completed.

---

### 2.7 FailureAnalyzer

`FailureAnalyzer` classifies the final result.

Possible failure types include:

* `SUCCESS`
* `TEST_FAILURE`
* `SYNTAX_ERROR`
* `UNSAFE_COMMAND_BLOCKED`
* `NO_PATCH_GENERATED`
* `UNKNOWN_FAILURE`

This helps analyze why an agent run failed.

---

### 2.8 ReportWriter

`ReportWriter` generates human-readable reports, including:

* `trace.md`
* `eval.md`
* `final_report.md`

These files are useful for debugging, presentation, and GitHub demonstration.

---

## 3. Agent Loop Example

For `task_01_single_file_bug`, the expected loop is:

```text
Step 1: dir
Step 2: type test_calculator.py
Step 3: type calculator.py
Step 4: python -c "...modify calculator.py..."
Step 5: pytest -q
Step 6: FINAL
```

The final evaluator then runs pytest again to verify the result independently.

---

## 4. Design Principle

The core design principle is:

```text
The model decides.
The harness executes.
The evaluator verifies.
The report explains.
```
