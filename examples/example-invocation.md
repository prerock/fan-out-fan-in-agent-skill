# Example Invocations

Copy-paste prompts for running the fan-out / fan-in pattern. Adapt the bracketed
parts. These work whether your agent spawns real subagents or you run the passes
manually in separate sessions.

---

## A. Frame the problem (do this once, before fanning out)

```
We are going to use a fan-out / fan-in approach on this problem:

  [STATE THE PROBLEM]

Write a single worker brief that every independent worker will receive. It must
specify:
  - the exact objective,
  - the output format (a ranked list of findings, each with a one-line rationale),
  - the boundaries / scope,
  - what "done" looks like.
Keep it tight enough that two workers could not accidentally do the same thing.
```

## B. Fan out — dispatch N independent workers

Run this **N times in fresh, isolated contexts** (3–5 is typical). Use a
cheaper/faster model for these. They must not see each other's output.

```
You are one independent worker in a panel. Work ONLY from the brief below and your
own reasoning. Do not assume any other worker exists.

BRIEF:
  [PASTE THE WORKER BRIEF FROM STEP A]

Return: a ranked list of findings (most to least important). For each finding give
one line of rationale and, where possible, a checkable piece of evidence. Be
concise — no preamble.
```

## C. Fan in — the orchestrator review

Run **once**, with a more capable model. Paste all N worker outputs.

```
You are the orchestrator for a fan-out / fan-in panel. Below are N independent
worker outputs for the same problem. They overlap and may conflict.

Produce a single consolidated answer:

1. CORROBORATED / HIGH PRIORITY — points raised independently by multiple workers,
   or raised once with strong checkable evidence. Rank these at the top.
2. PLAUSIBLE / LOWER PRIORITY — points from a single worker that are reasonable but
   unconfirmed. Keep, marked lower-confidence.
3. DROPPED — points that are wrong, contradicted, or rest on a faulty assumption.
   List them WITH the reason each was dropped.
4. CONFLICTS — where workers disagree, arbitrate with reasons (or name a focused
   tie-breaker question).

Weigh evidence, not just vote counts: a single worker with a verifiable fact can
outrank a majority that is confidently wrong. End with the final ranked
recommendation.

WORKER OUTPUTS:
  [PASTE WORKER 1 ...]
  [PASTE WORKER 2 ...]
  [PASTE WORKER N ...]
```

## D. Iterate (only if the orchestrator flagged gaps)

```
The orchestrator flagged these open questions / unresolved conflicts:

  [LIST]

Re-run a focused fan-out on ONLY these. Same independent-worker rules. Then fan in
again and update the consolidated answer.
```

---

## Worked sketch

Problem: *"Review this migration plan for risks we've missed."*

- **Frame**: brief asks each worker for a ranked list of risks + why + how to
  check.
- **Fan out (5× Sonnet, isolated)**: worker outputs overlap on "no rollback
  step" and "downtime window unclear" but each also raises unique items.
- **Fan in (1× Opus)**:
  - *Corroborated*: "no rollback step" (4/5 workers) → top priority.
  - *Plausible*: "connection-pool exhaustion" (1 worker, but with a concrete
    mechanism) → keep, lower priority, suggest a load test.
  - *Dropped*: "data loss on primary key change" → contradicted by the schema in
    the plan; reason recorded.
  - *Conflict*: workers split on whether the maintenance window is long enough →
    orchestrator asks one tie-breaker worker to estimate it.
- **Result**: one ranked risk list plus an auditable dropped-with-reasons section.
