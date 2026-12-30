# Nobati specs

These files define everything the app does. The code does not: it is disposable. Anyone should be able to delete the code, read only this folder and the design files, and build the same app again with any language, database or framework.

## What is here

| File | What it defines |
|---|---|
| `rules/*.md` | Behaviour, as numbered rules |
| `api.yaml` | Every command, its inputs and its errors, and what each person sees |
| `copy.fa.yaml` | Every Persian text in the app, by key |
| `scenarios/*.yaml` | Tests as data: examples of the rules that any build must pass |
| `check.py` | Finds gaps: rules without scenarios, unknown commands, missing texts |

How screens look is in [the design system](../docs/design/design-system.md). Why the product works this way is in [the product spec](../docs/product-spec.md). How the current code is built is in [docs/engineering](../docs/engineering/), and none of that is needed to understand the behaviour.

**When files disagree:** rules win over scenarios, scenarios win over code, and specs win over the product spec. Fix the disagreement in the same change.

## Rules

- Every rule has an ID such as `WEEK-3`. IDs are never reused or renumbered. A removed rule keeps its ID with the word "Removed".
- A rule says what a person or another program can observe. It never names a library, a table or a class.
- Every rule has at least one scenario, unless it ends with **(judged)**. Those cannot be tested by data, and the rule says how to check them.

## Changing the app

1. Change the rule.
2. Add or change its scenarios, and run `./check specs`.
3. Run the scenarios. The new ones must fail. One that passes before the code exists tests nothing.
4. Change the code until they pass. Specs do not change in this step.

A bug is a missing scenario. Write the scenario first, then fix the code.

## Rebuilding from nothing

1. Delete `app/`.
2. Pick a stack and write the runner for the [scenario format](scenarios/README.md). It is small, because the scenarios are data.
3. Build in this order, one area at a time: basics, house, chores, setup, split, week, game, plan, demo, screens.
4. The build is finished when every scenario passes and the **(judged)** rules have been checked.
