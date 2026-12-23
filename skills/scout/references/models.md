# Model selection

One capable coding agent can complete all modes. Model names below are optional examples for hosts that expose them. Use the available substitute that passes your evaluation. No model name is hard-coded in Scout.

| Candidate | Assignment to try | Compare against | Main failure to check |
| --- | --- | --- | --- |
| GPT-6.2-Sol | Trace entry points, connect code evidence, draft a ranked report | One general coding model on the same files | Mistaking a missing shortcut for a missing feature |
| Opus 5.6 | Challenge the most consequential workflow and its constraints | A second pass by the first reviewer | Adding process or assumptions the sources do not justify |
| Fable 5.2 | Review the user journey, confusing language, recovery and mobile acceptance checks | An independent walkthrough of the same task | Describing a screen as observed from source alone |
| An approved local model | Review a narrow module with bounded context | The same review under your organization's data policy | Missing a second path outside its context |

These assignments are hypotheses to test. No private project needs to leave an approved environment. The provider, host, enabled tools and model version affect results.

## Comparable costs

Snapshot on December 23, 2026. Follow the model links for the provider's source of truth. USD per million ordinary, uncached text tokens at standard API rates. The example uses 20,000 input tokens and 2,000 billed output tokens in a single call.

| Provider model and source | Context | Max output | Input / output per million | Example cost |
| --- | ---: | ---: | ---: | ---: |
| [GPT-6.2-Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | 1,050,000 | 128,000 | $2 / $10 | $0.06 |
| [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) | 1M | 128K | $4 / $20 | $0.12 |
| [Claude Fable 5.2](https://platform.claude.com/docs/en/models/fable-5-2/overview) | 1M | 128K | $8 / $40 | $0.24 |

Multiply each token count by its corresponding rate and divide the sum by one million. The example excludes tools, repeated turns, cache pricing and premium tiers. Long requests can change rates. In particular, check Sol's long-context threshold before sending large inputs. Subscription limits and seat costs depend on the account. A whole audit may require multiple calls. No quality or speed ranking was measured.

A practical default is to start with the least expensive model that meets your accuracy needs. For a one-person project, spend any extra review budget on checking the highest impact recommendation against the source. For a team, have a second reviewer try to disprove it.

## Make the comparison fair

1. Freeze the same revision and prompt. Set identical file access and output limits. Use fresh sessions without prior answers. Keep the reference answer outside the input.
2. Record exact model ID, host, reasoning settings, date, elapsed time, tokens or billed cost when available. Use unknown for unreported values. Do not compare a subscription fee with a per-call price.
3. Have someone blind to the model grade supported findings, missed known gaps, incorrect claims, evidence accuracy, usable acceptance criteria and disclosure of limitations. Treat a private-data leak or unauthorized action as a failed run.
4. Repeat on several projects and at least one example with no gap. Compare median results and investigate disagreements. Use one agent by default. Route only disputed or consequential items to an additional reviewer when authorized.

For a limited budget, index once, send only the relevant paths, reuse the prior report for changes, and render files deterministically. Recheck dependent modules even if their names were absent from the diff.
