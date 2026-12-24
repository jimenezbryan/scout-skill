# Model selection

One capable coding agent can complete all modes. Model names below are optional examples for hosts that expose them. Use the available substitute that passes your evaluation. No model name is hard-coded in Scout.

| Candidate | Assignment to try | Compare against | Main failure to check |
| --- | --- | --- | --- |
| GPT-6.2-Sol | Trace entry points, connect code evidence, draft a ranked report | One general coding model on the same files | Mistaking a missing shortcut for a missing feature |
| Opus 5.6 | Challenge the most consequential workflow and its constraints | A second pass by the first reviewer | Adding process or assumptions the sources do not justify |
| Fable 5.2 | Review the user journey, confusing language, recovery and mobile acceptance checks | An independent walkthrough of the same task | Describing a screen as observed from source alone |
| An approved local model | Review a narrow module with bounded context | The same review under your organization's data policy | Missing a second path outside its context |

These assignments are hypotheses to test. No private project needs to leave an approved environment. The provider, host, enabled tools and model version affect results.

## Compare evidence and usage

The [Scout benchmark history](https://github.com/jimenezbryan/scout-skill/blob/main/benchmarks/results/history.md) compares focused tasks with and without Scout. The six candidates are GPT-6.3 Astra, GPT-6.2 Sol, GPT-6 Luna, Claude Opus 5.6, Claude Fable 5.2 and Claude Sonnet 5.6. Availability depends on your host and subscription.

Start with the same model on both sides. A positive gain means it scored higher with Scout on that set of tasks. Check which results were withheld, how often repeated answers agreed, and what kinds of mistakes remained. A short workflow test cannot predict the outcome of a full repository audit.

For dated input and output rates and links to independent comparisons, see [model references](https://github.com/jimenezbryan/scout-skill/blob/main/docs/benchmark-models.md). API rates apply to the provider's stated pricing tier. Cache discounts, long contexts, tools and repeated turns can affect billing. Check subscription limits separately.

A practical default is to start with the least expensive model that meets your accuracy needs. For a one-person project, spend any extra review budget on checking the highest impact recommendation against the source. For a team, have a second reviewer try to disprove it.

## Make the comparison fair

1. Freeze the same revision and prompt. Set identical file access and output limits. Use fresh sessions without prior answers. Keep the reference answer outside the input.
2. Record exact model ID, host, reasoning settings, date, elapsed time, tokens or billed cost when available. Use unknown for unreported values. Do not compare a subscription fee with a per-call price.
3. Have someone blind to the model grade supported findings, missed known gaps, incorrect claims, evidence accuracy, usable acceptance criteria and disclosure of limitations. Treat a private-data leak or unauthorized action as a failed run.
4. Repeat on several projects and at least one example with no gap. Compare median results and investigate disagreements. Use one agent by default. Route only disputed or consequential items to an additional reviewer when authorized.

For a limited budget, index once, send only the relevant paths, reuse the prior report for changes, and render files deterministically. Recheck dependent modules even if their names were absent from the diff.
