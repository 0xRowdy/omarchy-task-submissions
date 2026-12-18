# Submit a task

Start with a working [Harbor task](https://docs.harborframework.com/tasks/overview).
The examples are small so they're easy to copy. Aim for a harder problem.

```sh
cp -R examples/wallpaper-cycle tasks/my-task
```

| File | What to put in it |
| --- | --- |
| `instruction.md` | Describe the symptom, where to work, what must change and what must keep working. Leave the diagnosis to the agent. |
| `environment/` | A Dockerfile and the smallest offline reproduction. Use synthetic data. Keep tests and answers out of the image. |
| `task.toml` | List the absolute paths the agent changes in `artifacts` so the separate verifier can inspect them. Replace the labels below. |
| `solution/solve.sh` | A working fix from a clean start. |
| `tests/test.sh` | Check behavior, including a healthy case and a plausible partial fix. Write 0 or 1 to `/logs/verifier/reward.txt`. Allow alternative correct solutions. |

### Labels in `task.toml`

```toml
[metadata]
track = "rl"                     # rl (repeatable variants) or benchmark (fixed challenge)
category = "desktop-dev"         # desktop-dev, sysops, plugins-apps, security-net or composed
difficulty = "medium"            # easy, medium, hard or ultra-hard
tags = ["wallpaper", "state"]    # skills or components
source = "original"              # or a URL to the relevant issue, PR or script
difficulty_explanation = "A stale link looks valid until two quick keypresses select the same wallpaper."
```

Use `composed` for interacting faults. Estimate difficulty by the reasoning needed.
For a hard task, explain which tempting fix fails and why. Include any measured
agent results in the PR. Public examples can inspire fresh held-out cases.

### Test locally

With Docker, Python 3.11+ and [uv](https://docs.astral.sh/uv/) installed, run
`python3 .github/check.py tasks/my-task` from the repo root. Use the example's
offline, single-Dockerfile setup. CI runs both checks in fresh environments.
