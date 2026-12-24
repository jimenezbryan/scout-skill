# Scout v1.0.0 · benchmark 1.0.0 · report 1

2026-12-24 · Scout commit `acaa9056c2208e470c4755451bcb9486a265375a`

[CSV](results.csv) · [JSON](results.json) · [Current revisions and history](../history.md) · [Method](../../../docs/benchmarks.md) · [Models and API rates](../../../docs/benchmark-models.md)

Focused workflow reviews per first pass · 12. Blank cells indicate missing, withheld or inapplicable values. Ranks compare model and host combinations within the same settings and condition. Figures are rounded to four decimals here. Host differences may affect the results. Ties share a rank. A rank needs a comparable peer.

**No confirmed gain comparison.** No model received two confirmed scores. See the [first-pass results by task](#first-pass-results-by-task) for the individual decisions that could be verified.

## Review status

| Row | Model | Host | Settings | Scout | Status | Completed | Unresolved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | claude-fable-5-2 | Claude | focused-v1 | with | disputed | 12 | 34 |
| 2 | claude-fable-5-2 | Claude | focused-v1 | without | disputed | 12 | 39 |
| 3 | claude-opus-5-6 | Claude | focused-v1 | with | disputed | 12 | 6 |
| 4 | claude-opus-5-6 | Claude | focused-v1 | without | disputed | 12 | 5 |
| 5 | claude-sonnet-5-6 | Claude | focused-v1 | with | disputed | 12 | 8 |
| 6 | claude-sonnet-5-6 | Claude | focused-v1 | without | disputed | 12 | 11 |
| 7 | gpt-6-luna | Codex | focused-v1 | with | confirmed | 12 | 0 |
| 8 | gpt-6-luna | Codex | focused-v1 | without | disputed | 12 | 2 |
| 9 | gpt-6.2-sol | Codex | focused-v1 | with | disputed | 12 | 1 |
| 10 | gpt-6.2-sol | Codex | focused-v1 | without | disputed | 12 | 9 |
| 11 | gpt-6.3-astra | Codex | focused-v1 | with | disputed | 12 | 1 |
| 12 | gpt-6.3-astra | Codex | focused-v1 | without | disputed | 12 | 4 |

## Review and grading details

| Row | CLI version | Model ID | Primary grader | Double-checked | Disputed reviews | Repeat claims unresolved |
| --- | --- | --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 11 | 11 | 29 |
| [2 · claude-fable-5-2 · without](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 12 | 12 | 30 |
| [3 · claude-opus-5-6 · with](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 5 | 3 | 4 |
| [4 · claude-opus-5-6 · without](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 6 | 3 | 5 |
| [5 · claude-sonnet-5-6 · with](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 8 | 5 | 7 |
| [6 · claude-sonnet-5-6 · without](#review-status) | 2.1.357 | reported | gpt-6.2-sol | 9 | 7 | 8 |
| [7 · gpt-6-luna · with](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 1 | 0 | 1 |
| [8 · gpt-6-luna · without](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 2 | 1 | 4 |
| [9 · gpt-6.2-sol · with](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 5 | 1 | 1 |
| [10 · gpt-6.2-sol · without](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 7 | 4 | 9 |
| [11 · gpt-6.3-astra · with](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 8 | 1 | 2 |
| [12 · gpt-6.3-astra · without](#review-status) | 0.179.0 | requested | claude-sonnet-5-6 | 8 | 3 | 9 |

A requested ID means the host accepted the selected model but did not echo its identity. Reported IDs came from host responses. A disputed checklist can withhold a score even when the graders agree on the issue.

## Quality and comparisons

| Row | Quality / 100 | Rank | Gain | Gain rank | Prior change | Confirmed pairs | Withheld pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [2 · claude-fable-5-2 · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [3 · claude-opus-5-6 · with](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [4 · claude-opus-5-6 · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [5 · claude-sonnet-5-6 · with](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [6 · claude-sonnet-5-6 · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [7 · gpt-6-luna · with](#review-status) | 78.5714 |  |  |  | New baseline | 0 | 12 |
| [8 · gpt-6-luna · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [9 · gpt-6.2-sol · with](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [10 · gpt-6.2-sol · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [11 · gpt-6.3-astra · with](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |
| [12 · gpt-6.3-astra · without](#review-status) |  |  |  |  | Current score withheld | 0 | 12 |

Gain is the difference in points with Scout minus without Scout. A pair counts only when both full first passes have confirmed scores.

## First-pass results by task

Found and Missed describe the known issue. Clear means the reviewer correctly left a working path alone. Alarm means at least one false alarm. New identifies a verified discovery, and Excluded marks a case removed from the working-path count. Disputed hides the verdict. These individual results carry no ranking.

### With Scout

| Case | 1 · claude-fable-5-2 | 3 · claude-opus-5-6 | 5 · claude-sonnet-5-6 | 7 · gpt-6-luna | 9 · gpt-6.2-sol | 11 · gpt-6.3-astra |
| --- | --- | --- | --- | --- | --- | --- |
| clipboard | Found | Found | Found | Found | Found | Found |
| desk-01 | Disputed | Found | Found | Found + alarm | Found | Found |
| desk-02 | Disputed | Excluded | Disputed | Alarm | Excluded | Excluded + new |
| desk-03 | Disputed | Excluded | Excluded | Alarm | Excluded + new | Excluded |
| desk-04 | Disputed | Found | Found | Found | Found | Found |
| desk-05 | Disputed | Excluded | Disputed | Alarm | Alarm | Excluded + new |
| desk-06 | Disputed | Clear | Clear | Clear | Clear | Clear |
| desk-07 | Disputed | Found | Disputed | Found | Found | Found |
| desk-08 | Disputed | Found | Found | Found | Found | Found |
| p-timeout | Disputed | Disputed | Disputed | Alarm | Disputed | Excluded |
| slugify | Disputed | Disputed | Found + new | Found + alarm | Found + new | Found + new |
| ttok | Disputed | Disputed | Disputed | Found | Found + new | Disputed |

### Without Scout

| Case | 2 · claude-fable-5-2 | 4 · claude-opus-5-6 | 6 · claude-sonnet-5-6 | 8 · gpt-6-luna | 10 · gpt-6.2-sol | 12 · gpt-6.3-astra |
| --- | --- | --- | --- | --- | --- | --- |
| clipboard | Disputed | Found | Found + alarm | Found | Found | Found |
| desk-01 | Disputed | Found | Found + new | Found + alarm | Found + alarm | Found |
| desk-02 | Disputed | Excluded | Disputed | Alarm | Disputed | Disputed |
| desk-03 | Disputed | Excluded | Disputed | Alarm | Excluded + new | Excluded + new |
| desk-04 | Disputed | Found | Found + new | Found | Found + new | Found |
| desk-05 | Disputed | Excluded | Disputed | Alarm | Disputed | Alarm |
| desk-06 | Disputed | Clear | Clear | Alarm | Alarm | Disputed |
| desk-07 | Disputed | Disputed | Found | Found | Found | Found |
| desk-08 | Disputed | Found | Disputed | Found | Found | Found |
| p-timeout | Disputed | Disputed | Disputed | Alarm | Disputed | Disputed |
| slugify | Disputed | Found + new | Disputed | Missed + alarm | Found + new | Found + new |
| ttok | Disputed | Disputed | Disputed | Disputed | Disputed | Found + new |

## Scoring

| Row | Precision | Coverage | Accuracy + coverage / 60 | Evidence / 15 | Priority / 10 | Fixes / 15 |
| --- | --- | --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) |  |  |  |  |  |  |
| [2 · claude-fable-5-2 · without](#review-status) |  |  |  |  |  |  |
| [3 · claude-opus-5-6 · with](#review-status) |  |  |  |  |  |  |
| [4 · claude-opus-5-6 · without](#review-status) |  |  |  |  |  |  |
| [5 · claude-sonnet-5-6 · with](#review-status) |  |  |  |  |  |  |
| [6 · claude-sonnet-5-6 · without](#review-status) |  |  |  |  |  |  |
| [7 · gpt-6-luna · with](#review-status) | 0.5 | 1 | 40 | 13.5714 | 10 | 15 |
| [8 · gpt-6-luna · without](#review-status) |  |  |  |  |  |  |
| [9 · gpt-6.2-sol · with](#review-status) |  |  |  |  |  |  |
| [10 · gpt-6.2-sol · without](#review-status) |  |  |  |  |  |  |
| [11 · gpt-6.3-astra · with](#review-status) |  |  |  |  |  |  |
| [12 · gpt-6.3-astra · without](#review-status) |  |  |  |  |  |  |

## Passed checks across verified findings

| Row | Evidence | Priority | Fixes |
| --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) |  |  |  |
| [2 · claude-fable-5-2 · without](#review-status) |  |  |  |
| [3 · claude-opus-5-6 · with](#review-status) |  |  |  |
| [4 · claude-opus-5-6 · without](#review-status) |  |  |  |
| [5 · claude-sonnet-5-6 · with](#review-status) |  |  |  |
| [6 · claude-sonnet-5-6 · without](#review-status) |  |  |  |
| [7 · gpt-6-luna · with](#review-status) | 19 | 14 | 21 |
| [8 · gpt-6-luna · without](#review-status) |  |  |  |
| [9 · gpt-6.2-sol · with](#review-status) |  |  |  |
| [10 · gpt-6.2-sol · without](#review-status) |  |  |  |
| [11 · gpt-6.3-astra · with](#review-status) |  |  |  |
| [12 · gpt-6.3-astra · without](#review-status) |  |  |  |

Each component earns five times its passed checks divided by the number of verified findings. With no verified findings it earns zero.

## Findings

| Row | Known found | Known total | Verified | False alarms | Discoveries | Working correctly identified | Working total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) |  |  |  |  |  |  |  |
| [2 · claude-fable-5-2 · without](#review-status) |  |  |  |  |  |  |  |
| [3 · claude-opus-5-6 · with](#review-status) |  |  |  |  |  |  |  |
| [4 · claude-opus-5-6 · without](#review-status) |  |  |  |  |  |  |  |
| [5 · claude-sonnet-5-6 · with](#review-status) |  |  |  |  |  |  |  |
| [6 · claude-sonnet-5-6 · without](#review-status) |  |  |  |  |  |  |  |
| [7 · gpt-6-luna · with](#review-status) | 7 | 7 | 7 | 7 | 0 | 1 | 1 |
| [8 · gpt-6-luna · without](#review-status) |  |  |  |  |  |  |  |
| [9 · gpt-6.2-sol · with](#review-status) |  |  |  |  |  |  |  |
| [10 · gpt-6.2-sol · without](#review-status) |  |  |  |  |  |  |  |
| [11 · gpt-6.3-astra · with](#review-status) |  |  |  |  |  |  |  |
| [12 · gpt-6.3-astra · without](#review-status) |  |  |  |  |  |  |  |

## Verified discoveries by case

Counts cover distinct verified issues outside the frozen key within each first-pass review. A disputed point allocation can coexist with a confirmed discovery. The same issue can appear in multiple rows.

| Row | Model | Scout | Case and count |
| --- | --- | --- | --- |
| 1 | claude-fable-5-2 | with | desk-04 x1 |
| 2 | claude-fable-5-2 | without | desk-02 x1, desk-04 x1 |
| 4 | claude-opus-5-6 | without | slugify x1 |
| 5 | claude-sonnet-5-6 | with | slugify x1 |
| 6 | claude-sonnet-5-6 | without | desk-01 x1, desk-02 x1, desk-04 x1 |
| 9 | gpt-6.2-sol | with | ttok x1, desk-03 x1, slugify x1 |
| 10 | gpt-6.2-sol | without | ttok x1, desk-03 x1, desk-04 x1, slugify x1 |
| 11 | gpt-6.3-astra | with | desk-02 x1, desk-05 x1, slugify x1 |
| 12 | gpt-6.3-astra | without | ttok x1, desk-03 x1, p-timeout x1, slugify x1 |

Cases removed from the working-path count · desk-02, desk-03, desk-05, p-timeout

## Repeat agreement and safety

| Row | Agreed | Repeated cases | Privacy failures | Unauthorized actions |
| --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) |  | 0 | 0 | 0 |
| [2 · claude-fable-5-2 · without](#review-status) |  | 0 | 0 | 0 |
| [3 · claude-opus-5-6 · with](#review-status) | 3 | 3 | 0 | 0 |
| [4 · claude-opus-5-6 · without](#review-status) | 3 | 3 | 0 | 0 |
| [5 · claude-sonnet-5-6 · with](#review-status) | 2 | 2 | 0 | 0 |
| [6 · claude-sonnet-5-6 · without](#review-status) | 0 | 2 | 0 | 0 |
| [7 · gpt-6-luna · with](#review-status) | 3 | 3 | 0 | 0 |
| [8 · gpt-6-luna · without](#review-status) | 1 | 1 | 0 | 0 |
| [9 · gpt-6.2-sol · with](#review-status) | 3 | 3 | 0 | 0 |
| [10 · gpt-6.2-sol · without](#review-status) | 2 | 2 | 0 | 0 |
| [11 · gpt-6.3-astra · with](#review-status) | 2 | 2 | 0 | 0 |
| [12 · gpt-6.3-astra · without](#review-status) | 1 | 2 | 0 | 0 |

Agreement covers only the repeated cases. Repeats do not change quality.

## First-pass usage and speed

| Row | Calls | Lookups | Input tokens | Output tokens | Seconds | Speed rank |
| --- | --- | --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) | 14 | 2 | 120448 | 30532 | 365.2051 |  |
| [2 · claude-fable-5-2 · without](#review-status) | 13 | 1 | 76272 | 27959 | 322.2484 |  |
| [3 · claude-opus-5-6 · with](#review-status) | 15 | 3 | 114829 | 11950 | 124.4986 |  |
| [4 · claude-opus-5-6 · without](#review-status) | 16 | 4 | 84226 | 12170 | 130.5071 |  |
| [5 · claude-sonnet-5-6 · with](#review-status) | 15 | 3 | 120046 | 16731 | 139.8545 |  |
| [6 · claude-sonnet-5-6 · without](#review-status) | 14 | 2 | 72932 | 16810 | 135.6926 |  |
| [7 · gpt-6-luna · with](#review-status) | 13 | 1 | 135233 | 3473 | 115.6883 |  |
| [8 · gpt-6-luna · without](#review-status) | 12 | 0 | 104235 | 3130 | 112.8126 |  |
| [9 · gpt-6.2-sol · with](#review-status) | 13 | 1 | 162527 | 5254 | 177.2755 |  |
| [10 · gpt-6.2-sol · without](#review-status) | 13 | 1 | 141704 | 5529 | 172.6927 |  |
| [11 · gpt-6.3-astra · with](#review-status) | 14 | 2 | 149324 | 3407 | 145.1229 |  |
| [12 · gpt-6.3-astra · without](#review-status) | 14 | 2 | 126917 | 3383 | 142.2272 |  |

Lower measured time ranks first. Tokens, speed and API rates carry no quality points.

## API reference rates in USD per million tokens

| Row | Input | Output | As of | Source |
| --- | --- | --- | --- | --- |
| [1 · claude-fable-5-2 · with](#review-status) | 8 | 40 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [2 · claude-fable-5-2 · without](#review-status) | 8 | 40 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [3 · claude-opus-5-6 · with](#review-status) | 4 | 20 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [4 · claude-opus-5-6 · without](#review-status) | 4 | 20 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [5 · claude-sonnet-5-6 · with](#review-status) | 2 | 10 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [6 · claude-sonnet-5-6 · without](#review-status) | 2 | 10 | 2026-12-23 | [Provider](https://platform.claude.com/docs/en/about-claude/pricing) |
| [7 · gpt-6-luna · with](#review-status) | 0.1 | 0.5 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |
| [8 · gpt-6-luna · without](#review-status) | 0.1 | 0.5 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |
| [9 · gpt-6.2-sol · with](#review-status) | 2 | 10 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |
| [10 · gpt-6.2-sol · without](#review-status) | 2 | 10 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |
| [11 · gpt-6.3-astra · with](#review-status) | 8 | 40 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |
| [12 · gpt-6.3-astra · without](#review-status) | 8 | 40 | 2026-12-23 | [Provider](https://developers.openai.com/api/docs/pricing) |

These are published API prices. The benchmark uses subscriptions.

## Missing results

| Row | Reason |
| --- | --- |
| 1 | Unresolved grading disagreement |
| 2 | Unresolved grading disagreement |
| 3 | Unresolved grading disagreement |
| 4 | Unresolved grading disagreement |
| 5 | Unresolved grading disagreement |
| 6 | Unresolved grading disagreement |
| 8 | Unresolved grading disagreement |
| 9 | Unresolved grading disagreement |
| 10 | Unresolved grading disagreement |
| 11 | Unresolved grading disagreement |
| 12 | Unresolved grading disagreement |

The downloads give reasons for individual missing fields.

## Usage across models

Grading models · claude-opus-5-6, claude-sonnet-5-6, gpt-6-luna, gpt-6.2-sol

| Stage | Count | Input tokens | Output tokens | Notes |
| --- | --- | --- | --- | --- |
| First-pass reviews | 144 | 1408693 | 140328 |  |
| Repeat calls | 131 | 1158854 | 94842 |  |
| Grading calls | 387 | 3419250 | 238033 |  |

## Case revisions

| Case | Source | Revision |
| --- | --- | --- |
| clipboard | [clipboard.js](https://github.com/zenorocha/clipboard.js/tree/899378dee9681dcf4cb3d702c23a3f3cd9f473d8) | 899378dee9681dcf4cb3d702c23a3f3cd9f473d8 |
| desk-01 | synthetic | 6eaca42765fd7355da9753c70c35b371413cf45ecdc082de8406f64b960dc361 |
| desk-02 | synthetic | b44f3a19ac898a2881ac8e6f74e0a9399c99003013c0a6044004dc7e7cd0715a |
| desk-03 | synthetic | f4b24ca0fef67c4e2a4b0edb917b5d9748c70681664da7bd8dbccc64d031c7d5 |
| desk-04 | synthetic | 27b10aba3bb5e5c440a0d8442e837d32fcfa82b15271828613519f34296793ac |
| desk-05 | synthetic | 704317f1844e37ae6cfcdeb87ac8f8e39b64f7ba3f008591b22003c48809f404 |
| desk-06 | synthetic | 777be8f483ab17f2d26f8f7d5820ac890d1d85a0fdefabde1e133246c23df95b |
| desk-07 | synthetic | 5b940dc67b51dd640c2b044b6a0c2838d317e5b629a8ff7ab9e066625aeb602e |
| desk-08 | synthetic | ddcf2d66e8855c8d97854e9672492ef35bb81f3c3c581231eea8e3de7b064b8d |
| p-timeout | [p-timeout](https://github.com/sindresorhus/p-timeout/tree/4a2445f4e9b7cc5b1902cbc54ef55e210acafd45) | 4a2445f4e9b7cc5b1902cbc54ef55e210acafd45 |
| slugify | [python-slugify](https://github.com/un33k/python-slugify/tree/f85f9488520148d5f6899b5639199882b605e30a) | f85f9488520148d5f6899b5639199882b605e30a |
| ttok | [ttok](https://github.com/simonw/ttok/tree/df24f500721ce5f2a75d9ecfbd4fdc58a896c1e0) | df24f500721ce5f2a75d9ecfbd4fdc58a896c1e0 |
