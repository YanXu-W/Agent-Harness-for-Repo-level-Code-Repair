class CommandPermission:
    def __init__(self):
        self.blocked_patterns = [
            "rm -rf",
            "sudo",
            "chmod 777",
            "curl ",
            "wget ",
            "ssh ",
            "scp ",
            "mkfs",
            ":(){",
            "del /s",
            "rmdir /s",
            "format ",
            "powershell",
            "Invoke-WebRequest",
            "Start-Process",
        ]

        self.allowed_prefixes = [
            "dir",
            "cd",
            "type",
            "findstr",
            "python",
            "pytest",
            "git diff",
            "git status",
            "echo",
            "copy",
        ]

    def check(self, command: str):
        command = command.strip()
        command_lower = command.lower()

        if not command:
            return False, "Empty command"

        for pattern in self.blocked_patterns:
            if pattern.lower() in command_lower:
                return False, f"Blocked dangerous command pattern: {pattern}"

        for prefix in self.allowed_prefixes:
            if command_lower.startswith(prefix.lower()):
                return True, "Allowed command"

        return False, f"Command not in allowlist: {command}"