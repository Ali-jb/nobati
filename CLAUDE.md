# Nobati (نوبتی)

A Persian web app that helps people who live together agree on who does which chore. This version is a demo.

**Status:** milestones 1 to 5 of `docs/engineering/plan.md` are done, and the app is online at https://nobati.darkube.ir. Next is milestone 6.

## How we work

Specs first, tests as data, disposable code. `specs/` defines all behaviour. `app/` can be deleted and rebuilt from it.

1. Behaviour changes start in `specs/`: the rule, then its scenarios, then `./check specs`.
2. New scenarios must fail before any code is written.
3. Write code until they pass. Never change `specs/` to make code pass. If a scenario is wrong, stop, fix it in its own `spec` commit, and say so.
4. If a rule leaves a question open, do not decide it in code. Answer it in the spec.

## Read only what the task needs

| Task | Read |
|---|---|
| Any behaviour | `specs/README.md`, `specs/rules/01-basics.md`, then the one rules file of that area |
| API or view | `specs/api.yaml` |
| Tests | `specs/scenarios/README.md`, `docs/engineering/testing.md` |
| Code structure, stack | `docs/engineering/architecture.md` |
| A screen | `specs/rules/10-screens.md`, its page in `docs/design/screens/`, `docs/design/design-system.md` |
| Persian text | `specs/copy.fa.yaml`, and "Voice" and "The cat" in `docs/design/brand-book.md` |
| Commits, branches | `CONTRIBUTING.md` |
| Docker, settings | `docs/engineering/deployment.md` |
| Why something is so | `docs/decisions.md`, `docs/product-spec.md` |
| Planning the next version | `docs/next-versions.md` |

If documents disagree, the specs win on behaviour, the design system on looks and the brand book on words. Tell the founder.

## Checks

`./check` prints one line on success. On failure it names the scenario and the rule: read that rule, not the whole project. Full output is in `.check/last.log`; search it, do not read it whole. Run one area while working, and `./check all` before main.

## Who does the work

Keep token cost low. Give ordinary building to `builder` (Sonnet) and long runs to `runner` (Haiku). Use Opus only for the main session, the critical parts listed in `docs/engineering/plan.md`, and one `critic` review of each. Do small jobs yourself when briefing a helper would cost more.

## Rules that are easy to break

- No Persian text in code: every text comes from `specs/copy.fa.yaml`.
- Screens never work out who is next or what is allowed. The view tells them.
- Modules use each other only through `api.py`.
- Use the tokens in `docs/design/styles/tokens.css` and the styles in `docs/design/styles/components.css`. No raw colours or new fonts. Pages in `docs/design/screens/` are drawings, not app code.
- One brick button per screen or panel. No red for problems.
- No rankings, scores per person or counts of missed turns. An open turn never shows a name to the house.
- Never link a chore to women or men, including in example data.
- Nothing is loaded from other servers at runtime. Payment, SMS and login codes are pretend.

## Git

Work on a branch, rebase on `main`, run `./check all`, then `git merge --ff-only`. You may move finished work to `main` yourself when every check passes. Never push or release unless asked. Registry and Darkube passwords or tokens never go into the project.

## Working with the founder

- They know Scala and Python but not front-end. Make front-end choices yourself and explain them in plain words.
- Keep every project document in `docs/` or `specs/`. When a decision changes, update `docs/decisions.md`.
- After changing a design document, style or screen, run `python3 docs/design/build_pdf.py`.
