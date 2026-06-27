import subprocess
import time
from pathlib import Path

from harness.model_client import DeepSeekModelClient
from harness.permission import CommandPermission
from harness.trace_logger import TraceLogger


class AgentRunner:
    def __init__(
        self,
        task_id: str,
        task_description: str,
        repo_path: str,
        run_dir: str,
        model_name: str = "deepseek/deepseek-chat",
    ):
        self.task_id = task_id
        self.task_description = task_description
        self.repo_path = Path(repo_path)
        self.model_name = model_name

        self.model = DeepSeekModelClient(model_name=model_name)
        self.permission = CommandPermission()
        self.logger = TraceLogger(
            run_dir=run_dir,
            task_id=task_id,
            model_name=model_name,
        )

        self.messages = []

    def build_initial_messages(self):
        system_prompt = """
You are a software engineering agent working inside a Python repository on Windows CMD.

Important:
The current working directory is already the target repository root.
Do NOT use paths like tasks/task_01_single_file_bug/repo.
Only use local file names such as calculator.py and test_calculator.py.

You can inspect and modify files by outputting exactly ONE Windows CMD command at a time.

Rules:
1. Output only one command per step.
2. Do not include explanations.
3. Use Windows CMD commands, not Linux commands.
4. Use dir instead of ls.
5. Use type instead of cat.
6. Use findstr instead of grep.
7. Use commands such as dir, type, findstr, python, pytest, git diff.
8. Always inspect tests before modifying code.
9. Always run pytest -q before finishing.
10. When the task is fully solved and tests pass, output exactly: FINAL
11. Do not use markdown code fences.
12. Do not output PowerShell commands.

Useful command examples:
- List files: dir
- Read test file: type test_calculator.py
- Read source file: type calculator.py
- Run tests: pytest -q
- Edit files using Python:
  python -c "from pathlib import Path; p=Path('calculator.py'); text=p.read_text(); p.write_text(text.replace('old', 'new'))"

You are not allowed to run dangerous commands.
"""

        user_prompt = f"""
Task:
{self.task_description}

Repository path:
{self.repo_path}

Start by inspecting the repository.
"""

        self.messages = [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ]

    def clean_command(self, model_output: str):
        command = model_output.strip()

        # Remove markdown code fences if the model outputs them
        if command.startswith("```"):
            command = (
                command.replace("```cmd", "")
                .replace("```bash", "")
                .replace("```", "")
                .strip()
            )

        lines = [line.strip() for line in command.splitlines() if line.strip()]

        if not lines:
            return ""

        # Usually the actual command is the last non-empty line
        command = lines[-1]

        # Convert common Unix commands to Windows CMD commands
        lower = command.lower()

        if lower == "ls":
            command = "dir"
        elif lower.startswith("ls "):
            command = "dir " + command[3:]

        elif lower.startswith("cat "):
            command = "type " + command[4:]

        elif lower.startswith("grep "):
            command = "findstr " + command[5:]

        # Since cwd is already repo_path, remove repeated task paths if model uses them
        command = command.replace("tasks\\task_01_single_file_bug\\repo\\", "")
        command = command.replace("tasks/task_01_single_file_bug/repo/", "")
        command = command.replace("tasks\\task_01_single_file_bug\\repo", ".")
        command = command.replace("tasks/task_01_single_file_bug/repo", ".")

        return command

    def run_shell(self, command: str):
        start = time.time()

        result = subprocess.run(
            command,
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60,
        )

        duration = time.time() - start

        observation = (
            f"Return code: {result.returncode}\n\n"
            f"STDOUT:\n{result.stdout}\n\n"
            f"STDERR:\n{result.stderr}"
        )

        return result.returncode == 0, observation, round(duration, 2)

    def has_run_tests(self):
        for step in self.logger.steps:
            if "pytest" in step.get("action_input", "").lower():
                return True
        return False

    def run(self, max_steps: int = 20):
        self.build_initial_messages()

        for step in range(1, max_steps + 1):
            model_output = self.model.generate(self.messages).strip()
            command = self.clean_command(model_output)

            if command == "FINAL":
                if not self.has_run_tests():
                    observation = "You cannot finish before running pytest. Please run pytest -q first."

                    self.logger.log_step(
                        step=step,
                        action="blocked_final",
                        action_input=command,
                        observation=observation,
                        success=False,
                        duration_sec=0.0,
                        thought_summary="Blocked FINAL because tests were not run.",
                    )

                    self.messages.append({"role": "assistant", "content": command})
                    self.messages.append({"role": "user", "content": observation})
                    continue

                self.logger.log_step(
                    step=step,
                    action="FINAL",
                    action_input=command,
                    observation="Agent finished the task.",
                    success=True,
                    duration_sec=0.0,
                    thought_summary="Agent ended after running tests.",
                )
                break

            allowed, reason = self.permission.check(command)

            if not allowed:
                observation = f"Command blocked by permission layer: {reason}"

                self.logger.log_step(
                    step=step,
                    action="blocked_command",
                    action_input=command,
                    observation=observation,
                    success=False,
                    duration_sec=0.0,
                    thought_summary="The generated command was blocked.",
                )

                self.messages.append({"role": "assistant", "content": command})
                self.messages.append({"role": "user", "content": observation})
                continue

            success, observation, duration = self.run_shell(command)

            self.logger.log_step(
                step=step,
                action="shell",
                action_input=command,
                observation=observation,
                success=success,
                duration_sec=duration,
                thought_summary="Executed a model-generated shell command.",
            )

            self.messages.append({"role": "assistant", "content": command})
            self.messages.append({"role": "user", "content": observation})

        return self.logger.steps