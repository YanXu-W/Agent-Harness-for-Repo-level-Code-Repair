class FailureAnalyzer:
    def analyze(self, trace, eval_result, patch_stats=""):
        if eval_result["passed"]:
            return {
                "failure_type": "SUCCESS",
                "reason": "All tests passed after the agent patch.",
            }

        observations = "\n".join([s.get("observation", "") for s in trace])

        if "SyntaxError" in observations:
            return {
                "failure_type": "SYNTAX_ERROR",
                "reason": "The execution trace contains a Python SyntaxError.",
            }

        if "Command blocked by permission layer" in observations:
            return {
                "failure_type": "UNSAFE_COMMAND_BLOCKED",
                "reason": "The agent attempted to run a blocked command.",
            }

        if not patch_stats.strip():
            return {
                "failure_type": "NO_PATCH_GENERATED",
                "reason": "No code changes were generated.",
            }

        if "failed" in eval_result.get("stdout", "").lower():
            return {
                "failure_type": "TEST_FAILURE",
                "reason": "Tests still failed after the generated patch.",
            }

        return {
            "failure_type": "UNKNOWN_FAILURE",
            "reason": "The task failed, but no specific rule matched.",
        }