"""Run Harbor's no-op and reference agents against a submission or the examples."""

import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


def require(condition, message):
    if not condition:
        sys.exit(message)


def submission():
    # On pull_request, HEAD is the merge commit and its first parent is the base.
    diff = subprocess.check_output(["git", "diff", "--no-renames", "--name-only", "-z", "HEAD^1", "HEAD"])
    files = diff.decode().rstrip("\0").split("\0")
    match = re.match(r"tasks/[a-z0-9]+(?:-[a-z0-9]+)*/", files[0])
    require(match and all(f.startswith(match[0]) for f in files),
            "Submit exactly one folder under tasks/ using a lower-case, hyphenated name.")
    existing = subprocess.check_output(["git", "ls-tree", "HEAD^1", "--", match[0].rstrip("/")])
    require(not existing, "Choose a new task name.")
    return Path(match[0])


def validate(task):
    for path in task.rglob("*"):
        require(not path.is_symlink(), "Use regular files in the submission.")
        require(path.name not in {"compose.yml", "compose.yaml", "docker-compose.yml", "docker-compose.yaml"},
                "Use a single Dockerfile like the examples.")
    for name in ("instruction.md", "task.toml", "environment/Dockerfile", "solution/solve.sh", "tests/test.sh"):
        path = task / name
        require(path.is_file() and path.read_bytes().strip(), f"Missing or empty {path}")

    config = tomllib.loads((task / "task.toml").read_text())
    labels = config.get("metadata", {})
    for key, choices in {
        "track": ("rl", "benchmark"),
        "category": ("desktop-dev", "sysops", "plugins-apps", "security-net", "composed"),
        "difficulty": ("easy", "medium", "hard", "ultra-hard"),
    }.items():
        require(labels.get(key) in choices, f"Choose {key} from {', '.join(choices)}.")
    tags = labels.get("tags")
    require(isinstance(tags, list) and tags and all(isinstance(t, str) and t.strip() for t in tags),
            "Add your component or skill tags.")
    source = labels.get("source")
    require(isinstance(source, str) and re.fullmatch(r"original|https?://\S+", source),
            "Use a source URL or 'original'.")
    reason = labels.get("difficulty_explanation")
    require(isinstance(reason, str) and reason.strip(), "Explain the difficulty.")
    artifacts = config.get("artifacts")
    require(isinstance(artifacts, list) and artifacts
            and all(isinstance(a, str) and a.startswith("/") and ".." not in Path(a).parts for a in artifacts),
            "List absolute file paths in artifacts.")
    require(config.get("environment", {}).get("network_mode") == "no-network"
            and config.get("verifier", {}).get("network_mode") == "no-network"
            and config["verifier"].get("environment_mode") == "separate",
            "Keep the offline environment and separate verifier settings from the examples.")
    print(f"{task} | {labels['track']} | {labels['category']} | {labels['difficulty']}", flush=True)


def check(root, tasks, agent, expected):
    with tempfile.TemporaryDirectory() as jobs:
        subprocess.run(["uvx", "--no-config", "harbor@0.29.0", "run", "-p", str(root),
                        "-a", agent, "-o", jobs, "--job-name", "check"], check=True)
        results = [json.loads(p.read_text()) for p in (Path(jobs) / "check").glob("*/result.json")]
        require(sorted(r["task_name"] for r in results) == sorted(t.name for t in tasks),
                f"{agent} did not finish all tasks.")
        for result in results:
            reward = (result.get("verifier_result") or {}).get("rewards", {}).get("reward")
            if result["exception_info"]:
                sys.exit(result["exception_info"]["exception_message"])
            require(reward == expected,
                    f"{result['task_name']} expected {agent} reward {expected}, got {reward}.")


if __name__ == "__main__":
    root = submission() if sys.argv[1] == "--pr" else Path(sys.argv[1])
    tasks = list(root.iterdir()) if root == Path("examples") else [root]
    for task in tasks:
        validate(task)
    check(root, tasks, "nop", 0)
    check(root, tasks, "oracle", 1)
