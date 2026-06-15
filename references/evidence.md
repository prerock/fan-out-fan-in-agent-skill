# Evidence and Sources

Every non-obvious claim in [`../SKILL.md`](../SKILL.md) maps to a published
source below. The performance-vs-context figure
([`../assets/performance_vs_context.png`](../assets/performance_vs_context.png))
is **illustrative** — a stylised synthesis of the trends these sources describe,
not a reproduction of any single benchmark.

---

## 1. The patterns are established, named building blocks

**Anthropic — *Building Effective Agents* (Dec 2024)**
<https://www.anthropic.com/engineering/building-effective-agents>

- **Parallelization** has two variants that are exactly fan-out:
  - *Sectioning*: "Breaking a task into independent subtasks run in parallel."
  - *Voting*: "Running the same task multiple times to get diverse outputs."
  > "Parallelization is effective when the divided subtasks can be parallelized
  > for speed, or when multiple perspectives or attempts are needed for higher
  > confidence results."
- **Orchestrator-workers** is exactly fan-in:
  > "a central LLM dynamically breaks down tasks, delegates them to worker LLMs,
  > and synthesizes their results."
- **Evaluator-optimizer** supports the orchestrator-as-judge review step:
  > "one LLM call generates a response while another provides evaluation and
  > feedback in a loop."
- **Routing cheap vs. capable models** supports the model-assignment table:
  > "Routing easy/common questions to smaller, cost-efficient models like Claude
  > Haiku … and hard/unusual questions to more capable models like Claude Sonnet
  > … to optimize for best performance."

## 2. The cheap-workers / smart-orchestrator split, and the size of the win

**Anthropic — *How we built our multi-agent research system* (Jun 2025)**
<https://www.anthropic.com/engineering/multi-agent-research-system>

- Direct architectural match — Opus lead, Sonnet workers:
  > "a multi-agent system with Claude Opus 4 as the lead agent and Claude Sonnet 4
  > subagents outperformed single-agent Claude Opus 4 by **90.2%** on our internal
  > research eval."
- Separate context windows are the mechanism (the context-fidelity argument):
  > "Subagents facilitate compression by operating in parallel with their own
  > context windows, exploring different aspects of the question simultaneously
  > before condensing the most important tokens for the lead research agent."
  > "Each subagent also provides separation of concerns … which reduces path
  > dependency and enables thorough, independent investigations."
- More sampled tokens drive most of the gain (why fanning out helps at all):
  > "token usage by itself explains **80% of the variance**, with the number of
  > tool calls and the model choice as the two other explanatory factors."
- The cost caveat in "When NOT to use":
  > "multi-agent systems use about **15× more tokens** than chats … multi-agent
  > systems require tasks where the value of the task is high enough to pay for
  > the increased performance."
- Delegation discipline (the "frame the problem" step):
  > "Each subagent needs an objective, an output format, guidance on the tools and
  > sources to use, and clear task boundaries. Without detailed task descriptions,
  > agents duplicate work, leave gaps, or fail to find necessary information."
- The orchestrator-as-judge (fan-in) and a dedicated verification agent:
  the lead agent "synthesizes these results and decides whether more research is
  needed"; a separate CitationAgent verifies claims against sources.
- Scaling N to difficulty:
  > "Simple fact-finding requires just 1 agent … direct comparisons might need 2-4
  > subagents … complex research might use more than 10 subagents."
- Parallel speed-up:
  > "the lead agent spins up 3-5 subagents in parallel rather than serially …
  > these changes cut research time by up to 90% for complex queries."

## 3. LLMs are stochastic — one pass is one sample

**Anthropic — *multi-agent research system* (Jun 2025)** (same article)

> "Agents make dynamic decisions and are non-deterministic between runs, even with
> identical prompts."

This is the basis for the "draw several independent samples and look at agreement"
argument. Even with temperature pinned low, decoding and tool-ordering variation
mean repeated runs surface overlapping-but-different sets of findings.

## 4. Fidelity degrades as the context window fills

These motivate keeping each worker in the short-context regime (the figure).

- **Chroma — *Context Rot: How Increasing Input Tokens Impacts LLM Performance*
  (2025)** <https://research.trychroma.com/context-rot>
  Models do **not** use their context uniformly; measured performance declines as
  input length grows, even on simple tasks, across many current models.

- **Liu et al. — *Lost in the Middle: How Language Models Use Long Contexts*
  (TACL 2024)** <https://arxiv.org/abs/2307.03172>
  Accuracy is highest when relevant information is at the very start or end of the
  input and **degrades when it sits in the middle** of a long context — a U-shaped
  curve. This is the "lost in the middle" annotation on the figure.

- **Anthropic — *multi-agent research system*** (same article) reinforces the
  practical limit: when "the context window exceeds 200,000 tokens it will be
  truncated," which is why plans/results are offloaded and subagents run in
  separate windows.

---

## How the figure was built

[`../assets/make_plot.py`](../assets/make_plot.py) draws a stylised single-agent
accuracy curve that is high and flat while the window is lightly used, then rolls
off as it fills (with a small "lost in the middle" dip), against a flat
high-fidelity band representing many short-context workers. The shape encodes the
*direction and qualitative form* of the trends above; the absolute numbers are
illustrative and should not be cited as measurements. Re-run with
`python assets/make_plot.py`.
