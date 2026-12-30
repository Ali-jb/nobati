# Architecture

How the current code is built. Everything here is replaceable: behaviour lives in [specs](../../specs/README.md), and `app/` can be deleted and built again from them, with this stack or another.

## Shape: a modular monolith

One program, one database, one Docker image. Inside, the server is split into modules that match the spec areas, so one module can be thrown away and rebuilt without touching the rest.

```
app/
  server/nobati/
    core/          time, text cleaning, ids, errors: small and shared
    modules/
      house/  chores/  setup/  split/  week/  game/  plan/  demo/
    shell/         HTTP, storage, clock, start-up
  web/             the screens
  tests/           runners that play specs/scenarios
```

**What a module offers.** Each module has one public file, `api.py`, with its commands, what it does when a day or week begins, its part of the view, and the events it sends. Everything else in it is private.

**Rules between modules**
- A module uses another only through its `api.py`.
- Dependencies point one way: `split` depends on nothing, `week` uses `split`, `chores` and `house`, and `game` only listens to events.
- Modules never touch HTTP, the database or the clock. They are plain functions that get a house, a command and the moment. That makes them fast to test and easy to rebuild.
- An automatic check (import-linter) fails the build when one of these rules is broken.

## One request, step by step

1. The shell finds the caller from their cookie and loads the house.
2. It brings the house up to date: every day and week that began since the last visit is processed in order (BASE-3). So there is no background job.
3. The module runs the command.
4. The shell saves the house only if nobody else saved it in between. Otherwise it starts again from step 1, up to 5 times. This gives BASE-4 and BASE-5 without locks.
5. It builds the caller's view and returns it.

## Inside a module

Every `api.py` has the same shape, so the shell treats all modules alike:

```python
commands = {"markDone": mark_done, "takeTurn": take_turn}   # names from specs/api.yaml

PARTS = [WeekPart]                                          # its section of the house
events = {"member_left": on_member_left}                    # what it listens to

def mark_done(house, me, data, now): ...                    # raises Refused("not_yours")
def day_started(house, now): ...
def week_started(house, now): ...
def view(house, me, now) -> dict: ...                       # its part of the view
```

- The shell checks the shape of every input directly against `specs/api.yaml`, so the contract is written only once. Each module's section of the house is a Pydantic model.
- A command changes the house it was given. If it refuses, the shell throws that copy away, so nothing half-done is ever saved.
- The time, random choices and new ids are passed in, never fetched. The same input always gives the same result, which is what makes the scenarios reliable.
- `Refused(code)` is the only expected error, with a code from `specs/api.yaml`. Anything else is a bug: the house stays unchanged, the caller gets status 500, and the log keeps the details without personal data.

**Events** are plain function calls within the same request, in a fixed order, listed in one place in the shell:

| Event | Sent by | Heard by |
|---|---|---|
| `member_active`, `member_left` | house | setup, chores, week, game |
| `chore_changed` | chores | setup, week |
| `split_accepted` | setup | house, week |
| `turn_done`, `turn_undone` | week | split (credit and rounds), game |

`split` hears about turns through the shell and keeps only its own numbers. It never calls another module.

**When a day begins**, `week` closes the day before: offered turns move, unfinished ones open, old ones disappear. **When a week begins**, this follows, in this order: arriving members become active, accepted chore changes start, the split runs, turns are made, and the recap is written. `plan` is checked against the clock whenever it is needed.

## Storage and security

- The shell reaches storage through one small interface: find a house by device, invite or move code, save it if its version is unchanged, delete it, and remember wrong codes. It has two versions, MongoDB and memory, and the same scenarios run against both.
- The device secret is kept in a cookie that page scripts cannot read (`HttpOnly`, `SameSite=Lax`, and `Secure` on https). The database keeps only its hash.
- Commands accept only JSON from the app's own address, which stops other sites from sending commands in a member's name.
- The server keeps nothing in its own memory between requests, so it can be restarted or replaced at any time.
- Behind Darkube's proxy, the caller's address comes from the header named in the settings, and https is known from `PUBLIC_URL`.
- Each request writes one log line: command, result code and duration. No names, texts, ratings or secrets (QUAL-9).

## Data

| Collection | Holds |
|---|---|
| `houses` | One document per house, with a section for each module and a version number. Its devices, invite code and move codes are inside it, so joining is saved in one step too. Of device secrets and move codes only a hash is stored. |
| `tries` | Recent wrong codes for each address, under a hash of the address. They expire by themselves. |

A house is saved as one document, so a command is saved completely or not at all, and no database transactions are needed. Turns older than five weeks are dropped and only weekly credit is kept, so the document stays small.

## Choices

| Part | Choice | Why |
|---|---|---|
| Server | Python 3.14, FastAPI, Pydantic | You can read and review it |
| Database | MongoDB 8, official async driver (PyMongo) | You know it, and a house fits one document. The older Motor driver is past its end of life. |
| Screens | React with TypeScript, built by Vite | The most widely used combination, so agents write it well and help is easy to find |
| Controls | React Aria Components | Sliders, dialogs and choice lists that already work with keyboard, screen readers and right-to-left. These are the hardest parts to get right by hand. Its slider must be checked right-to-left in milestone 1, because its documentation does not confirm it. |
| Styles | The CSS files from the design system, used directly | They exist and are approved. A second styling system would only drift from them. |
| Server data in screens | TanStack Query | One query for the view, refreshed every 5 seconds and after each command. Covers waiting, errors and reconnecting. |
| Addresses | React Router | Only a few: `/`, `/house`, `/chores`, `/join/<code>` |
| Dates and digits | Built into the browser (`Intl`, Persian calendar) | No library needed |
| Install and offline | vite-plugin-pwa | Creates the installable app and keeps the last view |
| Shared types | Generated from `specs/api.yaml` | Screens cannot use a field the contract does not have |
| Quality tools | uv, Ruff, Pyright, import-linter, TypeScript strict, Biome | One fast tool per job, all with short output |

**Kept out on purpose:** a separate state library, a component kit with its own look, server-side rendering, a message queue, background workers and microservices. This version has no need that would pay for them.

## Rules for screens

- A screen shows the view and sends commands. It never calculates who is next, what is allowed or what someone may see. The view says so, in `step` and `can`.
- Every text comes from `specs/copy.fa.yaml`. No Persian text in code.
- One folder per screen, with its panels. Shared pieces go in `web/ui` only when a second screen needs them.
