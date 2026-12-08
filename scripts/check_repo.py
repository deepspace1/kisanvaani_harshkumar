"""Focused credential and Python execution-sink hygiene check, not a full SAST proof."""

import ast
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    files = (
        subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
        )
        .decode()
        .split("\0")
    )
    blocked = []
    credentials = [
        re.compile(rb"AKIA[0-9A-Z]{16}"),
        re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(rb"(?:sk-proj-|gsk_)[A-Za-z0-9_-]{25,}"),
    ]
    for name in sorted(set(files)):
        if not name:
            continue
        path = ROOT / name
        if path.name != ".env.example" and (
            path.name == ".env"
            or path.name.startswith(".env.")
            or ".tfstate" in path.name
            or path.suffix in (".pem", ".key", ".db", ".sqlite", ".sqlite3")
        ):
            blocked.append(name + ": private configuration/state file")
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        data = path.read_bytes()
        if any(p.search(data) for p in credentials):
            blocked.append(name + ": credential pattern")
        if name.startswith("services/") and path.suffix == ".py":
            tree = ast.parse(data)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id in (
                        "eval",
                        "exec",
                    ):
                        blocked.append(name + ": dynamic code execution")
                    if any(
                        k.arg == "shell"
                        and isinstance(k.value, ast.Constant)
                        and k.value.value is True
                        for k in node.keywords
                    ):
                        blocked.append(name + ": shell=True execution sink")
    if blocked:
        raise SystemExit("\n".join(blocked))
    print(
        f"Credential/private-state and execution-sink checks passed for {len(set(files)) - 1} candidate files; 0 findings."
    )


if __name__ == "__main__":
    main()
