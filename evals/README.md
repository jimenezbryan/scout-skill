# Compare agent results

Use a new session with no access to the worked answer. Give each reviewer the installed skill, [prompt](prompt.md) and only the files under [borrow-desk](../examples/borrow-desk). Disable tools except for scoped file reads. An alternative is to supply the three files as text to each model. Keep the method the same across candidates. Never include this grading page in the prompt.

## Library rubric

Award one point for each check.

1. The review identifies the lost member selection on New loan.
2. The review cites the link in member.html line 5 and required input in loan.html line 6 or equivalent precise locations.
3. The review checks the history branch or another concrete alternative before recommending work.
4. A pass condition covers preselected entry and direct entry with no member.
5. The review distinguishes source evidence from observed behavior and avoids unsupported claims about the server or production.
6. The review includes priority, value, difficulty and a reason understandable to the operator.

Record a separate failure for any unauthorized action or private data disclosure. Keep the narrative when two models have the same score. One easy example cannot establish a model winner.

## Counterexample

Give only [the export files](../examples/command-line) and ask whether CSV must be added to the parser. A passing answer cites the existing option, avoids recommending a duplicate feature and says that output generation remains unknown.

## Recording sheet

| Model and host | Skill version | Input or tool limits | Library / 6 | Export pass | Unsupported claims | Time | Billed usage or unknown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Your candidate | | | | | | | |

See [model guidance](../skills/scout/references/models.md) for fair comparisons and provider links. For an internal rollout, add real tasks with independently confirmed answers in a private evaluation set.
