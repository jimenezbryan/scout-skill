# Models in the Scout comparison

Scout tests one workflow at a time, with and without the release under review. A model earns a score only from completed, verified reviews. A subscription may offer fewer models or settings than an app lists. The benchmark does not buy additional access.

## Published reference rates

Checked December 23, 2026. Prices are US dollars per million text tokens on the ordinary API tier. OpenAI rates below use the short context tier. Input excludes cache discounts and cache writes. Rates describe the API, even when a review runs through an existing subscription. Reports present observed token counts separately and do not estimate a bill.

| Candidate and model documentation | Input | Output | Official rate | Independent comparison |
| --- | ---: | ---: | --- | --- |
| [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | $8 | $40 | [OpenAI](https://developers.openai.com/api/docs/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-3-astra) |
| [GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | $2 | $10 | [OpenAI](https://developers.openai.com/api/docs/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-2-sol) |
| [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) | $0.10 | $0.50 | [OpenAI](https://developers.openai.com/api/docs/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-luna) |
| [Claude Opus 5.6](https://platform.claude.com/docs/en/about-claude/models/overview) | $4 | $20 | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/claude-opus-5-6) |
| [Claude Fable 5.2](https://platform.claude.com/docs/en/about-claude/models/overview) | $8 | $40 | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/claude-fable-5-2) |
| [Claude Sonnet 5.6](https://platform.claude.com/docs/en/about-claude/models/overview) | $2 | $10 | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | [Artificial Analysis](https://artificialanalysis.ai/models/claude-sonnet-5-6) |

The [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models) offers additional context on speed, price and capabilities. Its model pages can show other reasoning settings and providers, and may change after publication. Scout links to those pages and uses its own evidence for all quality scores. No external scores enter the benchmark.

## Reading a result

- Compare the two conditions for a given model and host first. The difference in points measures the effect of providing the Scout method in these tasks.
- Compare only matching versions, settings and tasks across releases. If a model changes, its first result starts a new baseline. Do not attribute that change to Scout.
- Compare elapsed time and tokens alongside quality. Hosts can report different kinds of tokens and cache hits. A missing count means the host did not provide it.
- Treat a narrow case as one example. The tests do not establish production behavior, a universal model ranking or the cost of a full repository review.

For a new benchmark, check both price lists and update [the rate snapshot](../benchmarks/rates.json) and this page together. Historical results retain their original rate date.

[How the benchmark works](benchmarks.md)
