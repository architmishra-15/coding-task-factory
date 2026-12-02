# Coding Task Factory
Archit Mishra · Innodata AI Hackathon · Track 1

Generate five Click feature-development tasks from one pinned upstream release. Each task uses Click's public parameter conversion hook to turn a real command-line option into a typed value.

## Reproduce
Use Python 3.12, Git, Docker and Harbor 0.25.0. Run from the submission directory.
```sh
git clone --depth 1 --branch 8.5.1 https://github.com/pallets/click click
python generate.py click generated
pip install harbor==0.25.0
harbor run -p generated/dailywindow -a nop -k 1 -o runs --job-name baseline --no-delete -y
python check_reward.py runs/baseline nop
harbor run -p generated/dailywindow -a oracle -k 1 -o runs --job-name reference --no-delete -y
python check_reward.py runs/reference oracle
```
The GitHub Actions workflow regenerates and compares the entire suite before running both agents on each task. Inspect the uploaded pytest output, JUnit files and Harbor trial results.

## Technical design
The generator reads the local source, checks the clean commit, locates ParamType with Python's AST and checks each proposed public name. It discovers regression test modules and compiles declarative behavioral contracts into instructions, a source patch, CLI integration cases and a Harbor package. Feature expectations are specified independently of the implementation. Extend the catalog in contracts.py. This release intentionally uses a curated catalog and a single extension point. Repeated generation produces the same five tasks.

| API | Behavior under evaluation |
|---|---|
| ByteSize | Exact binary unit scaling and lexical validation |
| PortSet | Inclusive ranges, deduplication and sorted output |
| KeyValueMap | First-delimiter parsing, empty values and conflicting labels |
| DailyWindow | Midnight rollover, invalid clock times and empty windows |
| OrderedMask | Sequential enable/disable operations and last-write precedence |

## Evidence and interpretation
The verifier invokes the upstream regression tests before scoring the feature cases. Each case exercises an actual Click command through CliRunner. Any regression failure sets reward to zero. Otherwise reward equals passing feature cases divided by all feature cases. Infrastructure errors leave reward unset. Build steps fetch dependencies, while tests run locally inside the container.

The nop and oracle agents are controls for missing and correct implementations. They do not measure the performance of a particular coding model. The tests target behavior visible to command authors and CLI users. Other Click APIs and undisclosed edge cases remain outside this suite.

## Reused components and tools
Click 8.5.1 (BSD-3-Clause), pytest, Git, Docker, Harbor 0.25.0, GitHub Actions and OpenAI Codex for development assistance. The generator requires no model API or credentials. Click remains in its upstream repository and the environment fetches the exact commit at build time.

## Walkthrough and observed failure
[Watch the captioned demo](https://architmishra-15.github.io/coding-task-factory/). Reproduce the recorded mutation with `python experiment.py click` after installing pytest. It generates five packages in a temporary directory, verifies the daily-window reference, then removes midnight rollover. Six feature cases still pass and the overnight case detects the fault.

Development correction: the initial slim Docker image omitted the less pager used by Click tests. Its first reference trial passed all eight new ByteSize cases but failed 24 upstream pager cases. The generator now installs less, and the workflow also checks regression JUnit output on nop runs to prevent that environment failure from masquerading as a valid baseline.

## Verified Harbor results
[Ten completed Docker trials](https://github.com/architmishra-15/coding-task-factory/actions/runs/46934179176) ran with Harbor 0.25.0. All five nop trials earned 0.0 and all five oracle trials earned 1.0. Upstream regressions passed on every trial. The evidence directory preserves per-trial verifier logs and rewards. The suite contains 39 new feature cases.
