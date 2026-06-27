# Failure Taxonomy

This document defines the failure types used by the Agent Harness.

The goal of failure taxonomy is to make agent runs easier to debug.  
Instead of only knowing that a task failed, the harness should provide a rough explanation of why it failed.

---

## 1. SUCCESS

### Meaning

The agent successfully solved the task.

### Condition

The final evaluator runs the test command and all tests pass.

Example:

```text
pytest -q
2 passed