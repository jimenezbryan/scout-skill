# Scout release benchmarks

Compare a model's quality **with and without Scout** on the same focused workflow reviews. Gain is the score with Scout minus the score without it, in points. A second comparison tracks the same configuration across Scout releases. For example, scores of 84 with Scout and 78 without yield a gain of 6. If the previous comparable release scored 82 with Scout, the release change is 2.

These examples explain the arithmetic. Only versioned reports contain measured results. See [models and external references](benchmark-models.md) for candidate IDs, sources and price dates. External leaderboards supply context only.

[First release findings](../benchmarks/results/v1.0.0/notes.md) · [Release history](../benchmarks/results/history.md)

## What each model sees

Each model gets eight fictional workflows and four small public projects at fixed revisions. The fictional pairs cover friction, existing functionality, permissions and recovery. Each pair includes a working path. The public projects are ttok, clipboard.js, python-slugify and p-timeout.

Both sides start fresh with the same task, main source, excerpts and response format. Only the Scout side receives the tagged skill and evidence rules. Each review can request two additional excerpts of up to 60 lines each. Reviewers see the listed sources through this controlled interface. The answer key stays with the graders. The limit applies to source exploration. Token usage can vary.

| Stage | Reviews per available model | Reviews for six models |
| --- | ---: | ---: |
| First pass on 12 cases in both conditions | 24 | 144 |
| Two further attempts on four preselected cases in both conditions | 16 | 96 |
| Total | 40 | 240 |

The four ttok pilot reviews count toward the first pass when their configuration matches. The four preselected repeats are `ttok`, `clipboard`, `desk-01` (printing labels) and `desk-02` (repair permissions). Each case contributes once to quality. Agreement describes only the preselected cases with three independently completed and confirmed attempts. It compares the decisions and known issues identified after duplicate removal. The denominator shows how many cases qualify. A repeated case can be consistently wrong.

### Reproducing the inputs

The [public task definitions](../benchmarks/fixtures/public) identify the pinned commits and SHA-256 checksums for the 16 source files. Fetching verifies each file before it can enter a review. The runner never installs or executes those projects. The [controlled fixtures](../benchmarks/fixtures/controlled) have matching tests for the working and broken versions. Each controlled revision hashes the visible source, settings, tests and notes. The original suite has seven known problems and five working paths.

The harness includes the answer keys for independent auditing. Keep the harness out of the review session. The runner starts each CLI in a fresh temporary working directory, disables review tools, and sends only the permitted data over standard input. The Scout condition adds the release's `SKILL.md` and `references/evidence.md` in quick mode. Both conditions use the same JSON response contract, with up to five findings. A follow-up carries earlier excerpts and the same task into a new turn.

The `focused-v1` settings use the default reasoning effort of each host and no explicit temperature override. The report records CLI versions, model IDs, and whether a host echoed the selected ID. A requested ID is weaker evidence than an ID in the response. A provider can update a model behind an unchanged name. Release comparisons describe matching recorded settings and cannot prove that provider internals stayed identical.

## Grading and scoring

For the initial configuration Claude Sonnet 5.6 grades the Codex reviews, with Claude Opus 5.6 as verifier. GPT-6.2 Sol grades the Claude reviews, with GPT-6 Luna as verifier. Each pair uses the same primary grader. If a grader becomes unavailable, the runner tries the next eligible model in [the configured order](../benchmarks/protocol.py). A grader change within a pair prevents comparison.

The primary grader receives the fixed key, applicable source evidence and an anonymous review. Model and Scout labels are withheld. Wording may still suggest the author. The runner prefers a primary grader from the other provider. A different model checks each pilot review, potential discovery, unresolved claim, safety flag and a reproducible sample of other reviews. Neither grader may review its own answer. The second grader gets the same evidence without the first verdict. Models may belong to the same family.

For the sample, take the first byte of SHA-256 over `scout-v1:` followed by the scheduled run ID. Values below 51 select about 20% of otherwise eligible reviews. See the [grading checks](../benchmarks/grading.py) for the exact rules.

| Measure | Maximum | How to check the score |
| --- | ---: | --- |
| Accuracy and coverage | 60 | Precision P is verified findings divided by verified findings plus false alarms. Coverage C is known issues found divided by the frozen known total. Award `120 × P × C / (P + C)` when both are positive. |
| Evidence | 15 | Check the location, reachable cause and limits of what the source proves. |
| Priority | 10 | Check operator impact and an order or urgency justified by effort and dependencies. |
| Actionable fixes | 15 | Check feasibility, protection of working behavior and a concrete acceptance test. |

The downloads expose the number of passed checks in each category. Each check in the last three rows earns five points. Average those points across distinct verified findings. Add the four components for quality out of 100. Unsupported citations can reduce evidence credit even when the issue is real. Duplicate findings earn no additional credit. A completed review with no claims has undefined precision. Finding none of the suite's known problems earns zero accuracy and coverage points. An incomplete review has no quality score.

A verified discovery counts toward precision in either condition. Coverage keeps its original denominator. If a discovery invalidates a working example, remove that case from the separate working-path count for every model. Consider adding the issue to the next benchmark version. A new discovery alone leaves earlier scores intact.

A grading disagreement withholds the affected score, dependent differences and ranks. When graders agree on findings but disagree on a checklist, the report can retain the counts and unaffected components. Privacy failures and unauthorized actions are separate counts and block a confirmed score.

## Reading the files

Each release folder contains `report.md`, `results.csv`, `results.json` and a `readme.md` summary. The CSV has one row per model, host, settings and condition. JSON includes the case revisions. Missing numbers are blank in CSV and null in JSON. The `missing` object identifies each reason. CSV encodes that object and the per-case decisions (`case_outcomes`) as JSON. The two case tables in Markdown show the same first-pass decisions. A disputed result stays hidden even if the dispute affects a single checklist point. No score is calculated on a convenient subset. A reported zero is a measured value.

- **Gain** requires two confirmed first passes on identical cases under the same model, host and settings. The pair counts show how many first-pass cases entered that comparison.
- **Prior change** uses the latest report of the preceding release. The model, host, settings, condition, benchmark, case revisions, comparison fingerprint and grading models must match. A replacement model starts a new baseline. Other unchanged models remain eligible.
- **Ranks** compare confirmed model and host combinations within each condition and settings group. Different hosts can influence results. Ties share a place. A single eligible result has no rank. Lower first-pass time wins the separate speed ranking.
- **Usage** separates first-pass review tokens, repeat calls and grading calls. Each CSV column prefixed with `shared_` describes a release total repeated on every row. Count it only once. Calls can include follow-up lookups. Missing measurements leave the corresponding total unavailable. Published API rates are dated reference prices in USD per million tokens. Subscription charges cannot be inferred from these measurements. Usage and speed carry no quality points.

Reports count unresolved first-pass findings separately from the number of disputed reviews and unresolved repeat findings. A single disputed review may have several open findings. Confirmed discoveries are grouped by case so the next suite can check them. Raw claims and grader notes stay private.

## Run a release

Start from the current main branch with the release tags available locally. The original v1.0.0 archive predates the benchmark runner. Use macOS or Linux, Python 3.9+, Git and existing signed-in Codex and Claude subscriptions. The initial run used Codex CLI 0.179.0 with file-based ChatGPT sign-in and Claude Code 2.1.357 with first-party subscription sign-in. Check your account's overage settings before starting. The adapters exclude API-key environment variables and have no paid API fallback. They cannot determine account-level billing or remaining allowance. Keep private state outside the checkout. The runner creates the directory with owner-only permissions. The local tests use fixtures and require no model calls.

```bash
python3 -m unittest discover -s tests -v
python3 -m benchmarks plan --release v1.0.0
python3 -m benchmarks run --release v1.0.0 --state "$HOME/.scout-benchmark" --fetch
python3 -m benchmarks status --release v1.0.0 --state "$HOME/.scout-benchmark"
python3 -m benchmarks publish --release v1.0.0 --state "$HOME/.scout-benchmark"
```

`--fetch` retrieves missing pinned public files. `run` includes the pilot and continues in batches after its checks pass. Use `pilot` instead to stop after the four initial reviews. A quota pause preserves progress and waits for a reset. Use `--no-wait` to exit at the pause. Run the same command with the same state directory to resume. Keep one runner per state directory. Check unavailable candidates, safety flags and pending grades before generating the report.

The run saves intermediate lookups, completed reviews and each grade independently. If an answer is invalid, the runner permits up to three attempts. Quota resets are tracked by provider. Without an explicit reset it waits an hour before retrying. Stop the command and rerun it later with the same state folder to continue. A change in the release, evidence, answer key or settings isolates the affected checkpoints. For changed reviewer rules or CLI versions use a new private state directory. Keep the original for audit and corrections.

## Publish and correct a report

The publish command writes local files under `benchmarks/results/`. Run the following offline check against the generated folder. It recalculates confirmed scores from counts, checks ranks and gains, and compares the rendered files with JSON.

```bash
python3 -m benchmarks.verify benchmarks/results/v1.0.0
```

Before sharing, check the version, commit, provider IDs, review settings, case revisions, grading usage and missing values. Recalculate scores and differences from the confirmed counts and points. Verify the three formats agree. Keep raw reviews, grading notes, checkpoints, account details, private code and copied leaderboard data out of Git.

Use the generated summary beside the model guidance in the repository README. Link the current report from the matching GitHub release and check the downloads and `benchmarks/results/history.md` after publication.

If a published judgment, calculation or use of evidence was wrong, recheck all affected reviews against the original commit, source snapshots and scoring rules. Update the verified inputs. Give the correction a short public explanation of what changed and why.

```bash
python3 -m benchmarks publish --release v1.0.0 --state "$HOME/.scout-benchmark" \
  --correction "Restored evidence credit after checking the cited line."
```

The first revision stays in `v1.0.0/`. The corrected report, downloads and summary go into `v1.0.0-r2/`, then `v1.0.0-r3/` and so on. The dated history marks older reports as superseded and links every revision. Each report links to that history. Corrections link back to the preceding revision. Reissue any later report whose comparison depended on the error. Refresh the README and GitHub release links. Keep the Scout tag and benchmark version unchanged.
