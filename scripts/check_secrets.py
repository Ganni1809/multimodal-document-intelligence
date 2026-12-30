"""Detect common credential formats without printing secret values."""
import re
from pathlib import Path

PATTERNS = {
    "GitHub token": rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}",
    "AWS access key": rb"(?:AKIA|ASIA)[A-Z0-9]{16}",
    "API key": rb"sk-[A-Za-z0-9_-]{24,}",
    "private key": rb"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",
}
SKIP = {".git", ".venv", "__pycache__", ".ruff_cache", ".pytest_cache"}


def main():
    findings = 0
    count = 0
    for path in Path(".").rglob("*"):
        if not path.is_file() or SKIP.intersection(path.parts):
            continue
        if path == Path("scripts/check_secrets.py"):
            continue
        count += 1
        data = path.read_bytes()
        for name, pattern in PATTERNS.items():
            if re.search(pattern, data):
                print(f"{path}: potential {name}")
                findings += 1
    print(f"Scanned {count} files; {findings} potential credential findings")
    return bool(findings)


if __name__ == "__main__":
    raise SystemExit(main())
