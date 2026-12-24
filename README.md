# Scout

**Find the everyday tasks your software makes harder than they need to be.**

Scout is an open-source [Agent Skill](https://agentskills.io/specification) from VirtualSync. It gives your coding agent a repeatable way to read a repository, trace a person's workflow, and rank improvements by value, difficulty and evidence.

[Start here](#start-here) · [Install](#install) · [Example PDF](examples/scout-example.pdf) · [Usage guide](docs/usage.md) · [Model comparison](skills/scout/references/models.md) · [Benchmarks](#release-benchmarks) · [Evidence rules](skills/scout/references/evidence.md) · [Limitations](docs/limitations.md)

> **Example**
> A librarian opens a member, clicks **New loan**, then has to type the member number again. Scout follows the link and the form, identifies where the selection gets lost and proposes a fix that preserves direct entry.

![Scout report showing the Borrow Desk workflow, its priority, value, effort and acceptance check](examples/scout-preview.png)

## Start here

| What you want to do | What you need | What you get |
| --- | --- | --- |
| See a finished review | A PDF viewer | A sample report with findings and a proposed plan |
| Render the included example | The Scout checkout and Python 3.9+ | An HTML report and files you can reuse |
| Review your own project | A coding agent with access to the project files | A ranked list of recommendations with source citations |
| Save a report from your review | Your agent, Python 3.9+, and a private output folder outside the project | HTML, JSON findings, and a draft plan |

[Open the example PDF](examples/scout-example.pdf) · [Run the local example](#try-it-in-a-minute) · [Review your own project](#ask-for-a-review)

## Install

Use an agent that can read files and follow instructions. The skill works without Orca, a server, a separate API key or a paid Scout account. Your agent's own usage and data policies apply. Python and Git are optional for a chat-only review.

From a tools directory **outside the project you want to review**, clone the published release. Review the instructions and helpers before installing.

```bash
git clone --branch v1.0.0 --depth 1 https://github.com/jimenezbryan/scout-skill.git
cd scout-skill
```

For [Codex](https://developers.openai.com/codex/skills/) on macOS or Linux, copy the entire skill into your personal directory. The check leaves existing installs alone.

```bash
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/scout" && test ! -L "$HOME/.agents/skills/scout" && cp -R skills/scout "$HOME/.agents/skills/scout"
```

For [Claude Code](https://code.claude.com/docs/en/skills), use its personal skill directory.

```bash
mkdir -p "$HOME/.claude/skills"
test ! -e "$HOME/.claude/skills/scout" && test ! -L "$HOME/.claude/skills/scout" && cp -R skills/scout "$HOME/.claude/skills/scout"
```

Open a fresh session in the project you want to review.

| Host | Invoke Scout in chat |
| --- | --- |
| Codex | `$scout quick` |
| Claude Code | `/scout quick` |
| Orca | Use the invocation for the coding agent running in the workspace |
| Other file-capable agents | Ask the agent to follow `skills/scout/SKILL.md` from your Scout checkout |

For Windows, manual installation, or troubleshooting discovery, see [installation options](docs/usage.md#installation-options).

## Ask for a review

Start with one person and one task. For the example above, open the Borrow Desk example folder as your project. Use the same pattern in your own checkout, with the role and task you care about.

```text
$scout quick
Follow a librarian from opening a member record to starting a new loan.
Give me up to five improvements, with evidence and one test per fix.
Use plain language. Keep the review read-only.
```

Paste the prompt into your agent's chat. In Claude Code, use `/scout quick` on the first line. For Borrow Desk, look for the missing member number when the librarian opens **New loan** from a member record. Open one citation yourself and confirm it supports the finding. A good acceptance check covers both entry points. Starting from a member should carry the number into the form. Opening the loan desk directly should leave the field blank.

For a shareable report, ask the agent to save its findings in a private output folder outside the project and run Scout's checker and renderer. [More prompts and report instructions](docs/usage.md)

| Need | Mode |
| --- | --- |
| A short list of opportunities | quick |
| A day in the life of one person | operations |
| Coverage across product areas | full |
| More evidence from authorized checks | deep |
| Impact of a code change | changes |
| Recheck earlier recommendations | verify |
| Convert selected findings into a proposal | plan |
| Compare reports across projects | portfolio |

## Try it in a minute

The included examples are fictional and run without a model. From the cloned repository, use Python 3.9+ with the standard library. Pick a fresh output directory.

```bash
python3 skills/scout/scripts/scout.py check examples/borrow-desk.json --repo examples/borrow-desk
python3 skills/scout/scripts/scout.py render examples/borrow-desk.json --repo examples/borrow-desk --out ../scout-demo
```

Open `../scout-demo/Report.html` in a browser. Use **Print all / PDF** to save a PDF. The folder also includes JSON findings, a feature inventory, a draft implementation plan and a comparison with a prior report when supplied.

The agent performs the analysis. The helper inventories Git paths, checks source references and renders findings supplied by the agent. It never calls a model. You can run the [second example](examples/command-line.json) to see how an outdated manual can mislead a reviewer.

## What can I trust?

The checker validates report structure and local citation ranges. To verify a recommendation, follow the cited path from the user's starting point to the result. Check whether an existing route already handles the task. Treat any claim about production behavior as unverified until someone checks it in the relevant environment.

Scout distinguishes findings supported by source code, behavior observed during a check, and hypotheses. Usage frequency and financial impact need evidence beyond the repository.

- [Examples and practical prompts](docs/usage.md)
- [Source of truth and scoring](skills/scout/references/evidence.md)
- [Model selection](skills/scout/references/models.md) and [dated API rates](docs/benchmark-models.md)
- [JSON format and helper commands](skills/scout/references/report.md)
- [Privacy, limitations and troubleshooting](docs/limitations.md)
- [Review quality and contributing](CONTRIBUTING.md)

## Release benchmarks

Does Scout help a model find real workflow problems? We give each model the same 12 tasks twice, once with Scout and once without it. A review earns credit for finding real issues, citing the right evidence, setting priorities and suggesting fixes that someone can test. Separate repeat runs check consistency on four tasks.

[How we score reviews](docs/benchmarks.md) · [Models and independent references](docs/benchmark-models.md)

[What we learned from v1.0.0](benchmarks/results/v1.0.0/notes.md) · [Download CSV](https://raw.githubusercontent.com/jimenezbryan/scout-skill/main/benchmarks/results/v1.0.0/results.csv) · [JSON](benchmarks/results/v1.0.0/results.json)

<!-- benchmark-summary -->
### Scout v1.0.0 · benchmark 1.0.0 · report 1

144 first-pass reviews across 12 cases. Graders flagged 51 reviews for unresolved differences. Only fully confirmed scores qualify for ranking.

Confirmed quality scores out of 100. Gain is measured in points.

| Model | Host | Settings | With Scout | Without Scout | Gain |
| --- | --- | --- | --- | --- | --- |
| gpt-6-luna | Codex | focused-v1 | 78.5714 |  |  |

No model had a confirmed score on both sides. The results cannot establish a gain from Scout.

Too few models qualified for a ranking with Scout.

[Full report](https://github.com/jimenezbryan/scout-skill/blob/main/benchmarks/results/v1.0.0/report.md) · [History and corrections](https://github.com/jimenezbryan/scout-skill/blob/main/benchmarks/results/history.md)
<!-- /benchmark-summary -->

**License** · [MIT](LICENSE). Fork, adapt and redistribute with the license notice. Contributions should use fictional or public examples only.
