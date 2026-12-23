# Scout

**Find the everyday tasks your software makes harder than they need to be.**

Scout is an open-source [Agent Skill](https://agentskills.io/specification) from VirtualSync. It gives your coding agent a repeatable way to read a repository, trace a person's workflow, and rank improvements by value, difficulty and evidence.

[Install](#install) · [Example PDF](examples/scout-example.pdf) · [Usage guide](docs/usage.md) · [Model comparison](skills/scout/references/models.md) · [Evidence rules](skills/scout/references/evidence.md) · [Limitations](docs/limitations.md)

> **Example**
> A librarian opens a member, clicks **New loan**, then has to type the member number again. Scout follows the link and the form, identifies where the selection gets lost and proposes a fix that preserves direct entry.

![Scout report showing the Borrow Desk workflow, its priority, value, effort and acceptance check](examples/scout-preview.png)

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

Open a fresh session in the project you want to review. In Orca, use the invocation for the selected provider. For Windows, manual installation or an agent without native skill discovery, see [installation options](docs/usage.md#installation-options).

## Ask for a review

```text
$scout quick
Review the daily work of a first-time operator in this checkout.
Give me up to five improvements, with evidence and one test per fix.
Use plain language. Keep the review read-only.
```

In Claude Code, start with `/scout quick`. You can also ask the agent to follow [SKILL.md](skills/scout/SKILL.md) by path. The words after the skill name describe the request to the agent. They are not shell commands.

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

Every ranked recommendation cites concrete files and lines. Scout labels source-backed findings, reproduced behavior and hypotheses separately. The checker verifies paths and line ranges. A human still needs to assess the meaning of the evidence. A repository alone cannot establish deployment, real usage or financial impact.

- [Examples and practical prompts](docs/usage.md)
- [Source of truth and scoring](skills/scout/references/evidence.md)
- [Model choices, costs and comparison protocol](skills/scout/references/models.md)
- [JSON format and helper commands](skills/scout/references/report.md)
- [Privacy, limitations and troubleshooting](docs/limitations.md)
- [Review quality and contributing](CONTRIBUTING.md)

**License** · [MIT](LICENSE). Fork, adapt and redistribute with the license notice. Contributions should use fictional or public examples only.
