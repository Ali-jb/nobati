# Working on Nobati

## Commit messages

```
type(area): what this does

Why, if it is not obvious.

Rules: WEEK-8, WEEK-9
```

- The first line is at most 72 characters, starts with a small letter, has no full stop, and reads as an instruction: "let a helper take an offered turn".
- `Rules:` lists the spec rules that this commit adds, changes or fulfils. It is required for `spec`, `feat` and `fix`.

| Type | For | May change |
|---|---|---|
| `spec` | Rules, scenarios, texts, API contract | `specs/`, `docs/` |
| `test` | Scenario runners and test tools | not `specs/` |
| `feat` | New behaviour that makes scenarios pass | not `specs/` |
| `fix` | A bug, after its scenario exists | not `specs/` |
| `refactor` | Same behaviour, better code | not `specs/` |
| `design` | Drawings, styles, brand | not `specs/` |
| `docs` | Other documents | not `specs/` |
| `build` | Docker, dependencies, tools, hooks | not `specs/` |

**Areas:** `basics`, `house`, `chores`, `setup`, `split`, `week`, `game`, `plan`, `demo`, `screens`, `quality`. Leave the area out when a commit is about the whole project.

Keeping `specs/` out of code commits means nobody can make a test pass by changing the test.

## Branches

`main` is always working, and its history is one straight line: no merge commits.

1. Start from main: `git switch -c feat/week-take-turn main`. One idea per branch, for a day or two at most.
2. Commit small steps, in the order `spec`, `test`, `feat`.
3. Before finishing, clean up the commits so that each one makes sense alone, then:

```
git rebase main
./check all
git switch main
git merge --ff-only feat/week-take-turn
git branch -d feat/week-take-turn
```

If `main` moved meanwhile, start again from the rebase. Rebase only your own branches, never `main`. Milestones get a tag, such as `m2-agreement`.

## Once per copy of the project

```
git config core.hooksPath .githooks
git config merge.ff only
git config pull.rebase true
```

The hooks check the message, keep `specs/` out of code commits, refuse commits directly on `main`, and run the fast checks.
