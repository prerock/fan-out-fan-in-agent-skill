# Fan-Out / Fan-In — *The Council & The Judge*

> A reusable agent **skill** that turns one unreliable LLM pass into a panel of
> independent workers plus a single strong judge — trading tokens for
> reliability on hard, open-ended, or high-stakes problems.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/type-agent--skill-1F3864.svg)](SKILL.md)

---

## What this is

LLMs are **stochastic** (the same prompt gives different answers each run) and
their accuracy **degrades as the context window fills**. This skill packages a
working method that addresses both at once:

1. **Fan out** — run the same problem through *N independent workers*, each in a
   fresh, short context (cheap/fast model).
2. **Fan in** — a single, more capable **orchestrator** (judge) reviews all the
   worker outputs, keeps what is corroborated, demotes what is weak, and discards
   what is wrong.

It is the [parallelization + orchestrator-workers + evaluator-optimizer
patterns](references/evidence.md) from Anthropic's *Building Effective Agents*,
packaged as a repeatable skill with the supporting evidence and a worked example.

![Performance vs. context window](assets/performance_vs_context.png)

*Why keep workers small: model fidelity drops as one context fills
("context rot" / "lost in the middle"). Fan-out keeps every worker in the
high-fidelity zone and only feeds the judge short, distilled summaries.
Figure is illustrative — see [references/evidence.md](references/evidence.md).*

## When to use it

Reach for it when **any** of these hold:

- Re-running a prompt gives a **different set/order of findings** each time.
- The problem is **open-ended** (research, planning, design review, audit,
  "what did we miss?").
- The input is **large** enough that one agent's context fills and quality drops.
- A **missed or wrong** answer is costly (deliverables, security, migrations).

**Don't** use it for simple/deterministic tasks, tightly sequential work with no
parallelism, or throwaway low-stakes jobs — it costs many times the tokens.

## Repository layout

```
fan-out-fan-in/
├── SKILL.md                       # the skill (method, rubric, model split, origin)
├── README.md                      # this file
├── LICENSE                        # MIT
├── assets/
│   ├── make_plot.py               # regenerates the figure
│   ├── performance_vs_context.png
│   └── performance_vs_context.svg
├── references/
│   └── evidence.md                # every claim → published source
└── examples/
    └── example-invocation.md      # copy-paste prompts
```

This mirrors the convention used by
[`anthropics/skills`](https://github.com/anthropics/skills): each skill is a
self-contained folder whose entry point is `SKILL.md` (YAML frontmatter +
instructions).

## Install / use

### As an agent skill
Copy the `fan-out-fan-in/` folder into your agent's skills directory:

| Agent | Path |
|-------|------|
| Claude Code | `~/.claude/skills/fan-out-fan-in/` |
| Codex / `.agents` | `~/.agents/skills/fan-out-fan-in/` |
| VS Code (workspace) | `.github/skills/fan-out-fan-in/` |

The agent loads [`SKILL.md`](SKILL.md) on demand when the task matches the
`description`. Then just describe a hard problem and ask it to "use the fan-out /
fan-in approach."

### By hand
Open [`examples/example-invocation.md`](examples/example-invocation.md) and run
the three prompt blocks: frame → fan out (×N, isolated) → fan in.

### Regenerate the figure
```bash
pip install matplotlib numpy
python assets/make_plot.py
```

## How it works (one screen)

| Step | Do | Model |
|------|----|-------|
| Frame | One explicit brief: objective, output format, boundaries | — |
| Fan out | 3–5 independent workers, fresh contexts, no cross-talk | cheap / fast |
| Return | Compact ranked findings + one-line rationale each | cheap / fast |
| Fan in | Deduplicate, rank, resolve conflicts, drop-with-reasons | capable |
| Iterate | Re-fan-out only on open gaps; stop when stable | mixed |

The orchestrator classifies every point as **corroborated / plausible / wrong /
conflict** and outputs a single ranked list plus a *dropped-with-reasons*
section. Full method and rubric in [`SKILL.md`](SKILL.md).

## Why it works (evidence)

- Anthropic ran an **Opus-lead + Sonnet-workers** system that **beat single-agent
  Opus by 90.2%**, and found **token usage alone explained ~80%** of the
  performance variance — separate context windows add usable capacity.
- Agents are **"non-deterministic between runs, even with identical prompts"** —
  so one pass is one sample; fanning out samples the distribution.
- Long-context accuracy is **not flat**: it degrades as the window fills
  ("context rot") and dips in the middle ("lost in the middle").

Sources and exact quotes: [`references/evidence.md`](references/evidence.md).

## License

[MIT](LICENSE) © 2026 Ziyou Zhou. You may reuse with attribution.

## Citation

If you build on this method publicly, citation is appreciated.

```bibtex
@misc{zhou_fanoutfanin_2026,
  title  = {Fan-Out / Fan-In: a workers-plus-judge skill for reliable LLM reasoning},
  author = {Zhou, Ziyou},
  year   = {2026},
  note   = {Agent skill. https://github.com/prerock/fan-out-fan-in-agent-skill}
}
```
