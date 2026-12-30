# Build plan

Each milestone ends with everything on `main`, all checks passing, and something to try.

| # | Milestone | Done when |
|---|---|---|
| 1 | **Foundation:** Docker, empty server and screens, scenario runners | `docker compose up` shows an empty page, the same image answers on its `darkube.app` address, and every scenario runs and fails |
| 2 | **Agreement:** house, chores, setup, split | Three people can reach an agreement through the API |
| 3 | **Living:** week, make-up cards | Weeks pass, chores rotate, and missed turns behave as specified |
| 4 | **Fun and sample house:** room, thanks, recap, plan, demo | The sample house plays the whole story through the API |
| 5 | **Screens:** setup, then the three tabs, then panels | The story can be played on a phone |
| 6 | **Ready to show:** quality rules, first real release | All scenarios pass, and the founder has tried it |

**To show something sooner** (founder, 2026-12-30): screens are built next to the server instead of after it, and the main story comes first: guess, total, split and "This week". Moving in and out, payment and settings follow.

**Later, not now:** a rebuild drill, in which one module is deleted and rebuilt only from the specs, without changing any of them.

Within a milestone, each area follows the steps in [testing.md](testing.md).

## Who does what

Most work goes to smaller, cheaper models. This is safe because the scenarios decide whether work is finished, not the model that did it.

| Model | Role | Does |
|---|---|---|
| Opus 5.6 | Main session | Specs and open questions, splitting work into tasks, the critical parts below, merging to `main` |
| Opus 5.6 | `critic` | One review of each critical part |
| Sonnet 5.6 | `builder` | Everything else: ordinary modules, scenario runners, screens, Docker |
| Haiku 5.5 | `runner` | Long or noisy runs, reported in a few lines |

**Critical parts**, where a mistake is costly or hard for a test to show:
- `core` and `shell`: time, bringing a house up to date, saving when two people act at once, device secrets
- `week`: the most rules, and the most ways for them to meet
- The view: what each person may see (BASE-10)

**Moving up:** a builder that fails the same scenario twice stops and reports. The main session then clarifies the spec, gives a better hint or takes over. It does not simply try again.

**Good tasks are small:** one area, the files to read, the check that must pass, and the branch. Builders run at the same time only when they work in different modules.
