# Omarchy task submissions

Turn a frustrating Omarchy bug into a task an AI agent can try, fail, and learn from. We're looking for **hard, reproducible problems** for reinforcement learning (RL) and [Omarchy Bench](https://0xsero.github.io/omarchy-bench/). Submit a working offline environment, a reference fix, and tests that can tell a complete repair from a convincing shortcut.

> **One-time contest · $1,000 prize pool**
>
> One month after launch, maintainers will select the **top 10 submissions**. Each wins **$100**.

[**Fork the repo**](https://github.com/0xSero/omarchy-task-submissions/fork) · [See a hard task](#a-harder-task-to-design) · [Build your submission](#build-your-submission) · [How judging works](#how-judging-works)

## What makes a good task?

**Press “Next background” twice quickly. Why does the same wallpaper appear twice?**

![Two quick presses take the broken wallpaper switcher from moon to sunset to sunset. The fixed version advances from moon to sunset to forest.](.github/assets/wallpaper-cycle.svg)

In our [wallpaper example](examples/wallpaper-cycle), the shell has already selected the sunset, but the link on disk still points to the moon. Reading only the link works when you press slowly. A second quick press exposes the bug.

You can reproduce the timing problem **without a desktop or a timer**. Pass the shell selection and the on-disk link to the function separately. Make them disagree to simulate the delay.

| Shell selection | Link on disk | Expected next wallpaper | What the test catches |
| --- | --- | --- | --- |
| Sunset | Moon | Forest | Reading stale state |
| Empty | Sunset | Forest | Ignoring the fallback |
| Forest | Moon | Moon | Forgetting to wrap around |
| Deleted image | Moon | Moon | Falling back to the link when a selection disappeared |

The [verifier](examples/wallpaper-cycle/tests/check.py) also tries lists of zero to eight wallpapers and checks that the original list stays unchanged. Any implementation that produces the right behavior can pass.

### Two runnable starting points

| Copy this example | What the agent repairs | What to borrow |
| --- | --- | --- |
| [Font aliases](examples/font-alias) · Easy | A font picker shows every alias. Keep `IBM Plex Mono` intact while dropping extra aliases. | **Benchmark** · A fixed set of inputs with precise expected outputs. |
| [Wallpaper cycling](examples/wallpaper-cycle) · Medium | Rapid keypresses repeat a background. | **RL** · Vary the list length, current selection, and stale state while keeping the rule stable. |

These examples are intentionally small. For a competitive entry, look for a failure that takes several clues to diagnose.

## A harder task to design

**The recorder forgets where it started.** This is an illustrative task idea inspired by [Omarchy's recording script](https://github.com/omacom/omarchy/blob/b7e2b6069b5c3aba1d474ce1a6b86db57fb2612e/bin/omarchy-capture-screenrecording).

### What the agent sees

> I started recording to `/home/demo/Client Demos`, changed my default video folder, and pressed Stop. The recorder tried to finish the clip in the new folder.
>
> Fix the scripts in `/app/bin`. Stop must finish the original clip exactly once. New recordings must use the new preference. Status must still work when the preferred folder is unavailable. Leave unrelated clips untouched.

### What the contributor builds

Give the container a fake home directory, two video folders, and a stand-in recorder that logs its arguments. The verifier can inspect files and calls without a GPU, display server, or real video.

| Test | Expected result |
| --- | --- |
| Start in `Client Demos`, switch to `Videos`, then stop | Finalize the original path, including its space, exactly once. |
| Stop a second time | No second finalization. An unrelated clip with the same filename in `Videos` stays byte-for-byte identical. |
| Start again | The new clip goes to `Videos`. This catches a fix that permanently pins the old folder. |
| Ask for status with the preferred folder missing | Return the correct state without creating a folder or starting a recording. |

For **RL**, generate repeatable variations with different paths and action sequences. For a **benchmark**, freeze a specific sequence so every agent faces the same case. Public submissions can inspire new held-out variants.

## Build your submission

### 1. Copy a working task

[Fork this repository](https://github.com/0xSero/omarchy-task-submissions/fork), clone your fork, then run these commands from its root. Replace `recording-handoff` with your own task name.

```sh
git switch -c recording-handoff
cp -R examples/wallpaper-cycle tasks/recording-handoff
```

Replace the example files with your own [Harbor task](https://docs.harborframework.com/tasks/overview). Keep the tests and reference solution outside the agent's starting image.

```text
tasks/recording-handoff/
├── instruction.md          What the agent sees
├── task.toml               Labels, output paths and offline settings
├── environment/
│   ├── Dockerfile          Builds the broken starting state
│   └── bin/                Your scripts and synthetic fixtures
├── solution/
│   └── solve.sh            Repairs a fresh copy
└── tests/
    └── test.sh             Checks behavior and writes the reward
```

Use regular files and a single Dockerfile. Create any needed symlinks inside the image. Keep the offline settings from the example. Replace personal data and credentials with synthetic fixtures.

### 2. Label the task

Edit [`task.toml`](examples/wallpaper-cycle/task.toml). The separate verifier needs the absolute paths of the files the agent repairs. Put `artifacts` at the top of the file, before any section heading.

```toml
schema_version = "1.4"
artifacts = ["/app/bin/record", "/app/bin/stop"]

[metadata]
track = "benchmark"
category = "desktop-dev"
difficulty = "hard"
tags = ["screen-recording", "shell", "state"]
source = "https://github.com/omacom/omarchy/blob/b7e2b6069b5c3aba1d474ce1a6b86db57fb2612e/bin/omarchy-capture-screenrecording"
difficulty_explanation = "Pinning the old path fixes Stop but sends the next recording to the wrong folder."

[environment]
network_mode = "no-network"

[verifier]
environment_mode = "separate"
network_mode = "no-network"
timeout_sec = 60
```

| Label | How to choose |
| --- | --- |
| `track` | `rl` for repeatable variations or `benchmark` for a fixed challenge. |
| `category` | `desktop-dev`, `sysops`, `plugins-apps`, `security-net`, or `composed` for interacting faults. |
| `difficulty` | `easy`, `medium`, `hard`, or `ultra-hard`. Estimate the reasoning required. Explain a tempting wrong fix in `difficulty_explanation`. |
| `tags` | Name the components or skills the task exercises. Include at least one. |
| `source` | Link to the relevant issue, PR, or script. Use `original` for your own scenario. |

### 3. Run the same checks as CI

You'll need Docker, Python 3.11+, and [uv](https://docs.astral.sh/uv/). No model API key is needed.

```sh
python3 .github/check.py tasks/recording-handoff
```

Harbor starts each run from a clean environment. [`tests/test.sh`](examples/wallpaper-cycle/tests/test.sh) writes a single number to `/logs/verifier/reward.txt`.

| Run | Expected reward | If it fails |
| --- | :---: | --- |
| `nop` · Leave the task untouched | **0** | Check that the starting state reproduces the bug and the verifier detects it. |
| `oracle` · Run your reference fix | **1** | Check the solution, output paths, and what the separate verifier receives. |

Also try a **partial fix** yourself. If fixing only the first symptom earns a 1, add a test for the behavior it still breaks.

### 4. Open a pull request

Submit **one new folder per PR** under `tasks/`. Use lowercase letters, digits, and hyphens. Keep edits inside that folder.

```sh
git add tasks/recording-handoff
git commit -m "Add recording handoff task"
git push -u origin recording-handoff
```

[Open a pull request](https://github.com/0xSero/omarchy-task-submissions/compare) and fill in the [PR template](.github/pull_request_template.md). A useful description can be this short.

> Stop uses the latest preference even when the clip started elsewhere. My tests reject a patch that always reuses the first folder. They also check that a second Stop leaves an unrelated clip untouched.

If you tested a model, include its name and how many attempts passed.

## How judging works

[GitHub Actions](.github/workflows/check.yml) checks the folder, labels, and both Harbor rewards. Maintainers review the task itself and select the ten winners using these [review labels](https://github.com/0xSero/omarchy-task-submissions/labels).

| Review label | What reviewers look for |
| --- | --- |
| `realistic` | Would an Omarchy user recognize the problem? Does the environment reproduce the cause? |
| `challenging` | Does the agent have to diagnose a failure, reconcile conflicting state, or reason across files? |
| `accurate-labels` | Do the track, difficulty, source, and tags match the work involved? |
| `strong-tests` | Do the checks reject shortcuts, accept other correct fixes, and protect healthy behavior? |

[Browse existing Omarchy tasks](https://0xsero.github.io/omarchy-bench/#catalog) · [Copy a template](examples) · [See open submissions](https://github.com/0xSero/omarchy-task-submissions/pulls)
