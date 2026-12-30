# Testing

The agent writes and runs the tests. The founder reviews the specs and tries the app at milestones. Tests are data in [specs/scenarios](../../specs/scenarios/README.md), so they outlive any version of the code.

## Test-first, in batches

For each area, in this order:

1. **Spec.** Rules and scenarios are agreed, and `./check specs` passes.
2. **Red.** `./check red <area>` plays the scenarios before the code exists. All of them must fail. One that passes proves nothing and is fixed.
3. **Green.** Code is written until `./check <area>` passes. `specs/` cannot change in these commits, and the commit hook refuses it. A wrong scenario goes back to step 1 as its own commit.
4. **Prove.** `./check mutants <area>` makes small deliberate mistakes in the code. Each one that no test notices means a missing scenario.

Whole areas are done at once because of cost. In [one small experiment](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html), agents that repeated the cycle for every single test used about 3 to 8.5 times as many tokens, without clearly better code, and often skipped or faked the failing step. Here a script checks that step.

## Layers

| Layer | What runs | Time limit | When |
|---|---|---|---|
| `specs` | Completeness check of the specs | 1 s | Every commit |
| `code` | Formatting, types, module boundaries | 10 s | Every commit |
| `split` | Split vectors on the pure calculation | 1 s | When split changes |
| `api` | All API scenarios, with storage in memory | 20 s | Every change, one area at a time |
| `db` | The same scenarios against real MongoDB | 60 s | Before main |
| `screens` | Screen scenarios in a browser | 90 s | When screens change, and before main |
| `mutants` | Deliberate mistakes | 5 min per area | When an area is finished |

Time limits are goals to hold, and the runner reports a layer that passes its limit. Layers run from fast to slow and stop at the first one that fails.

## Commands

| Command | Does |
|---|---|
| `./check` | `specs`, `code`, `split` and `api` |
| `./check week` | Only the scenarios of one area |
| `./check WEEK-S04` | One scenario, with every step shown |
| `./check db` | The API scenarios on a real MongoDB, which Docker starts and removes |
| `./check all` | Everything needed before main |

Parts that need the app report "not built yet" until it exists.

## Keeping token use low

Every line a test prints is read, and paid for, by the agent. So the runners follow these rules:

1. **Success is one line:** `api ok: 212 scenarios, 9 s`.
2. **Failure is short.** At most 5 failures of at most 8 lines each: the scenario, the step, expected and found, and the rule ID. The rest goes to `.check/last.log`, which is searched and not read in full.
3. **The rule ID replaces searching.** The agent reads that one rule, not the whole project.
4. **Small files.** One rules file per area. Working on an area means reading its rules, its scenarios and its module.
5. **Only what changed.** One area while building, everything once before main.
6. **No agent in the browser.** A script plays the screen scenarios. The agent opens a browser itself only to find the cause of a failure it cannot explain.
7. **Pictures only when something moved.** The runner keeps an approved picture of each screen and compares new ones itself. The agent looks only at screens that differ, once.
8. **Long runs go to a helper.** The `runner` helper, on the smallest model, runs `mutants` and `all`, and reports only what failed. See [who does what](plan.md#who-does-what).
9. **A fresh session per area.** Old test output is not carried along.

## What the founder checks

At the end of each milestone: about ten minutes in the sample house, following the demo story, plus the list of open questions. Specs and Persian texts are worth reading closely, because everything else follows from them.
