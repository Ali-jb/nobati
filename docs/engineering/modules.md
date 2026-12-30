# Contracts between the server's modules

Each function and event below is what one module may count on from another. Everything else is private. Members and chores are passed as ids unless a type is named. "Week" is the date of its Saturday.

Order, for events, day and week starts, and views: `split`, `plan`, `house`, `chores`, `setup`, `week`, `game`, `demo`. A module may import only from those before it in this list, through their `api.py`. To reach a later one, it sends an event: `now.send(house, "name", key=value)`.

## split (numbers only, imports nothing)

| Function | Does |
|---|---|
| `owners(types, ratings, cannot, totals) -> list[int]` | The pure calculation (SPLIT-2, SPLIT-6), used by the test vectors |
| `plan_week(house, week, chores, people, ratings, given=None) -> dict[chore, person]` | Splits a week and remembers its points, owners and people. `chores` is a list of `(id, type)`, only `turn` and `split`, in chore order. `ratings` is `{person: {chore: number}}`. With `given`, it uses those owners instead of calculating. |
| `turns_made(house, week, counts)` | How many turns each chore has that week |
| `draft(house, week, chores, people, ratings, remaining) -> dict[chore, person]` | The same for a later week, remembering nothing. `remaining` is a list of `(chore, type, person)`: unfinished turns of this week that count as done by them, with the type the turn has now. |
| `balance(house, me, people, week) -> dict` | `{"house": ..., "mine": ...}` of the view (SPLIT-12) |
| `forget(house)` | Clears the history (HOUSE-22) |

It hears `turn_done`, `turn_undone` and `member_left`.

## plan

`start(house, now)` begins the trial. `has_everything(house, now) -> bool` is PLAN-2.

## house

Types `HousePart` and `Member`.

| Function | Does |
|---|---|
| `members(house)`, `active(house)` | Members in joining order |
| `arriving(house) -> Member or None` | The one who is moving in |
| `name_of(house, member) -> str` | Also for people who left |
| `is_living(house) -> bool` | |
| `start_living(house, now)`, `back_to_setup(house, now)` | Called by `setup` only. `back_to_setup` makes an arriving member ordinary. |
| `activate(house, member, now)` | Called by `setup` when a week starts. Sends `member_active`. |
| `remove(house, member, now)` | Leaving or being removed (HOUSE-17). Sends `member_left`. |

## chores

Type `Chore`: `id`, `name`, `icon`, `type`, `days` (names such as `sat`, in week order). This module also keeps the ratings, and all changes that need everyone, including `proposeRemoval`.

| Function | Does |
|---|---|
| `chores(house) -> list[Chore]`, `chore(house, id) -> Chore or None` | As they are now, in chore order |
| `chores_ahead(house) -> list[Chore]` | As they will be next week, with accepted changes |
| `is_shared(chore) -> bool` | Type is `turn` or `split` |
| `is_finished(house) -> bool` | `finishChores` was used |
| `rating(house, member, chore) -> int or None`, `set_rating(house, member, chore, value, now)` | |
| `clear_changes(house)` | HOUSE-22 |

When a week starts, it applies the accepted changes.

## setup

| Function | Does |
|---|---|
| `take_agreed(house) -> dict or None` | The owners of a move-in draft that begins this week. Once. |
| `wants_draft(house) -> bool` | Someone is arriving, has rated everything, and there is no draft |
| `place_draft(house, owners, now)` | Puts the move-in draft in place, with no acceptances |

`setup` calculates the first draft itself with `split.owners`, without history. A move-in draft needs this week's turns, so it sends `draft_wanted` and `week` answers with `place_draft`. When a week starts, it activates the arriving member if everyone accepted, otherwise it drops the draft, and `week` makes a new one after making the turns. It also does HOUSE-22.

## week

Type `Turn` (see its `model.py`): among others `id`, `chore`, `name`, `type`, `week`, `state`, `done_by`, `done_at`, `for_everyone`, and `helped`, the member whose turn it was before `done_by` took it over.

| Function | Does |
|---|---|
| `turns(house, now) -> list[Turn]` | Every turn of the last five weeks that has not disappeared |
| `seen(house, now) -> list[Turn]` | Those that a view shows now |

## game

| Function | Does |
|---|---|
| `turns_to_thank(house, me, now) -> set[turn id]` | The turns I can thank for now. The shell adds `sendThanks` to their `can`. |

## Events

| Event | Values | Sent by | When |
|---|---|---|---|
| `member_joined` | `member` | house | After they are in the list |
| `member_active` | `member` | house | An arriving member became active |
| `member_left` | `member`, `was` (`active` or `arriving`) | house | After they are out of the list and in `former` |
| `chore_changed` | `before`, `after`: `Chore` or None | chores | A chore was added, edited or removed for real |
| `change_accepted` | `change` id | chores | Next week's chores are now different |
| `rated` | `member`, `chore` | chores | |
| `split_accepted` | `owners` | setup | After `start_living`. `week` makes the first turns. |
| `agreement_ended` | | setup | HOUSE-22, after `back_to_setup` |
| `draft_wanted` | | setup | |
| `turn_done`, `turn_undone` | `turn` id, `chore` id, `type`, `person`, `week` it was made for | week | |
| `news` | `to`: list of member ids, or None for every active member, `key`, `values` | any | `game` keeps the news. Keys and values are in `api.yaml`. |

## View

Each module's `view` returns whole top-level fields: `split` none, `plan` `plan`, `house` `me` and `house`, `chores` `chores` and `changes`, `setup` `step`, `setup` and `draft`, `week` `turns`, `reminder`, `cards` and `balance`, `game` `news`, `room` and `recap`, `demo` `demo`. The shell adds `time`, and keeps only those in `house.former` whom a turn in the view names.
