# Source of truth

Match each claim to evidence that can actually prove it. Use the highest applicable evidence for that question. If sources disagree, show the discrepancy and narrow the claim.

| Question | Strongest useful source | What it cannot establish |
| --- | --- | --- |
| What should happen? | Current user brief, role rules and approved product decisions | What shipped |
| What can a role do? | Permission checks and server enforcement at the reviewed revision, plus authorized role tests | A hidden button alone proves no access boundary |
| What does this revision do? | Reachable route, command or exported API traced through its implementation and tests | Deployment or actual adoption |
| What is live? | Published version tied to a commit or artifact and authorized runtime observation | Every user saw it or used it |
| How often does it happen? | Approved aggregates with time window, population and denominator | Motive, causation or exact time saved |
| Was a change successful? | Repeatable acceptance check on the named version | A green unrelated suite, a closed ticket or a missing diff is insufficient |

## Confidence

- **observed** — Reproduced in a named environment. Describe the action, visible result and check performed. A mock demonstrates mock behavior only.
- **supported** — Reachable source evidence supports this particular behavior. Cite a relative file and line, plus what the line establishes. Qualify scope and flags.
- **hypothesis** — A plausible consequence or feature idea with a stated assumption. Name the smallest check that could disprove it. Keep it out of the immediate queue.

For a missing feature, search labels, synonyms, routes, alternate entry points and tests. Describe the path examined. Prefer “the reviewed form asks for the recipient again” over a claim that no version supports the action. Separate a real observation from a proposed cost saving.

## Ranking

Give each item one value score. **5** protects a consequential or frequently blocked action, **4** removes a repeated step from a core task, **3** helps a smaller group, **2** improves occasional convenience and **1** is cosmetic. Give the reason. When usage is unknown, call the estimate provisional.

**Small** reuses an existing control or filter. **Medium** connects surfaces or requires new state and failure handling. **Large** changes shared contracts, permissions, stored data or a process across services.

- **Now** for supported or observed high-value work with a clear safe next step. Reserve urgent language for demonstrated impact.
- **Next** for useful work that depends on an earlier change or needs more coordination.
- **Later** for narrower benefits or validation of a hypothesis.

Within a priority, order by value, then smaller effort. A dependency can override the order. Record it. Never equate code size with effort. Do not invent ROI, deadlines or a defect where a business rule explains the behavior.

## Sources for Scout itself

The installed SKILL.md controls the review workflow. This file controls scoring. The bundled validator and report contract define the interchange format. Examples are fictional demonstrations. Model availability comes from the active host. For changing features, prices and installation details, consult current provider documentation. Record version mismatches instead of silently resolving them.
