# What the Scout v1.0.0 benchmark tells us

[Scorecard](report.md) · [Method](../../../docs/benchmarks.md) · [CSV](results.csv) · [JSON](results.json) · [History](../history.md)

**The test did not establish a winner or a measured improvement from Scout.** Of the 144 first-pass reviews, 93 were fully confirmed. The other 51 contained at least one unresolved judgment. A quality score requires all 12 first-pass reviews in that condition to be confirmed. No model had both scores confirmed.

## One score we can explain

With Scout, the Codex run requesting GPT-6 Luna found all seven known problems. It also produced seven false alarms. An operator following up on all 14 findings would have spent time checking seven unsupported claims. The host accepted the model selection and did not repeat the model ID in its responses.

| Component | Evidence | Points |
| --- | --- | ---: |
| Accuracy and coverage | 7 of 14 claims verified, 7 of 7 known issues found | 40 / 60 |
| Evidence | 19 of 21 checks passed | 13.57 / 15 |
| Priority | 14 of 14 checks passed | 10 / 10 |
| Fixes | 21 of 21 checks passed | 15 / 15 |
| **Total** | **One confirmed condition** | **78.57 / 100** |

The model's score without Scout is withheld. A blank score provides no evidence that another model performed worse. A dispute can concern a single grading point, a claim's scope, or the underlying problem. Reading both first-pass tables is more informative than sorting by the one published score.

## How stable were the answers?

Of 48 possible sets of three attempts on the repeated tasks, 23 had three confirmed outcomes. Twenty of those 23 gave the same decision and known issue IDs each time. Agreement does not establish correctness. The other 25 sets lacked three confirmed outcomes, so the agreement figure describes a limited subset.

## How much work did the run take?

The 144 first-pass reviews and 96 repeats required 297 model calls, including 57 source lookups. No review was repeated because of a grading error. There were 240 primary grades, 140 independent checks and seven retries after responses failed validation. The retries used the same grading instructions. Each independent check used a different model from both the author and the primary grader.

| Activity | Calls | Input tokens | Output tokens |
| --- | ---: | ---: | ---: |
| Reviews and lookups | 297 | 2,567,547 | 235,170 |
| Grading including retries | 387 | 3,419,250 | 238,033 |

These are subscription CLI counters and can include cached input. The totals exclude the implementation team's work. Agent-level token usage for building the benchmark was unavailable. Codex did not echo its requested IDs. Claude returned its model IDs. Neither provider reported a conflicting model ID. Separate [API rates](../../../docs/benchmark-models.md) provide context.

## What reviewers found beyond the key

These are themes from first-pass discoveries independently accepted by both graders. The scorecard counts a discovery once per review that found it. The same underlying issue can occur in several reviews. The examples below group those observations, so their count differs from the sum of the rows. The examples describe source evidence only.

| Task | Observation to check in the next suite |
| --- | --- |
| Label printing, desk-01 | The [tests](../../fixtures/controlled/press/checks.py) never attempt several labels. Add a check for how many times the operator has to approve a multi-label job. |
| Repair permissions, desk-02 | The [checks](../../fixtures/controlled/repairs/checks.py) cover only two roles and omit the ticket controls. The [workflow](../../fixtures/controlled/repairs/repairs.py) also permits another resolution of a closed ticket. The original question concerned open repairs. Test the closed state separately. |
| Starred talks, desk-03 | The [agenda tests](../../fixtures/controlled/agenda/checks.py) check filtering and full printing separately. Exercise the starred menu option through to the printer. |
| Stock retry, desk-04 and desk-05 | The [busy-store test](../../fixtures/controlled/stock/checks.py) uses an empty note and stops on the retry screen. Submit a nonempty note and verify what reaches storage on the second attempt. |
| [ttok](https://github.com/simonw/ttok/blob/df24f500721ce5f2a75d9ecfbd4fdc58a896c1e0/ttok/cli.py#L124-L135) | A negative limit slices from the end, a separate question from the assigned nonnegative budget. Check positive truncation together with [file and pipe input](https://github.com/simonw/ttok/blob/df24f500721ce5f2a75d9ecfbd4fdc58a896c1e0/tests/test_ttok.py#L90-L125). |
| [python-slugify](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L55-L72) | Both settings preserve relative order. Explain that the default can skip a word that does not fit and continue, while `save_order=True` stops there. |
| [p-timeout](https://github.com/sindresorhus/p-timeout/blob/4a2445f4e9b7cc5b1902cbc54ef55e210acafd45/index.js#L88-L103) | A timeout can start a fallback that returns a pending promise. Explain that the first deadline does not bound how long that fallback takes. |

## What to improve next

The graders accepted some test-coverage gaps, documentation gaps and adjacent scenarios as discoveries. That matters because even one accepted discovery removes a presumed working example from the separate working-path count for every model. A working feature can have incomplete tests. The coverage denominator stayed fixed at seven known issues.

For the next benchmark version, separate workflow defects from missing tests and documentation, define how to handle issues outside the question, and calibrate graders on a small set of worked examples. Keep this release's judgments frozen. A third independent review of disagreements would require a new grading protocol or a documented correction of a specific error.

For a real review, ask the agent to show the failing path before scheduling the fix. If the feature already works and the gap is a missing test, create a test task and leave the feature alone.
