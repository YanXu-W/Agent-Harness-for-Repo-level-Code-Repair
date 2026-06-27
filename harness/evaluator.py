import subprocess
import time
from pathlib import Path


class TestBasedEvaluator:
    def __init__(self, repo_path: str, test_command: str):
        self.repo_path = Path(repo_path)
        self.test_command = test_command

    def run_tests(self):
        start = time.time()

        result = subprocess.run(
            self.test_command,
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60,
        )

        duration = time.time() - start

        return {
            "test_command": self.test_command,
            "passed": result.returncode == 0,
            "return_code": result.returncode,
            "stdout": result.stdout[-4000:],
            "stderr": result.stderr[-4000:],
            "duration_sec": round(duration, 2),
        }

    def get_git_diff(self):
        result = subprocess.run(
            "git diff --stat",
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
        )
        return result.stdout