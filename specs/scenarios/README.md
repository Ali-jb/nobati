# Scenario format

Scenarios are data. A thin runner in any language plays them against the API, and a second one plays the screen scenarios in a browser. Only the runners are written again for a new stack.

```yaml
area: week
scenarios:
  - id: WEEK-S01                       # area and number, never reused
    title: Nobody can mark someone else's turn
    covers: [WEEK-4]                   # the rules this example shows
    start: trio                        # a named start from starts.yaml
    steps:
      - {now: "mon 19:00"}
      - {as: sara, do: markDone, with: {turn: dishes@mon}, fails: not_yours}
      - {as: arash, do: markDone, with: {turn: dishes@mon}}
      - {as: sara, see: {turns.dishes@mon.state: done, turns.dishes@mon.done_by: arash}}
```

Every scenario starts with an empty app and plays its start first. Keep each one short: one idea, the fewest steps that show it.

## Steps

| Step | Meaning |
|---|---|
| `now: "mon 19:00"` | Set the clock. Time only moves forward. |
| `as: sara, do: command, with: {...}` | Send a command. It must succeed. |
| `as: sara, rates: {toilet: 5, ...}` | Short for one `rate` command per chore |
| `..., fails: code` | It must fail with this error, and the caller's view must stay the same. |
| `..., call: name` | Give the thing this command made a name for later steps: a chore, a change, or a returned `code`. |
| `as: sara, see: {path: expected}` | Read the view and compare. |
| `as: sara, nowhere: [a, b]` | None of these keys or values appear anywhere in the view. |
| `..., gives: {code: {length: 8}}` | The command returned exactly these fields next to `view`. |
| `together: [step, step]` | Send these commands at the same moment. With `one_fails: code`, exactly one of them must fail, with this error. In screen scenarios it can hold taps too: the same tap twice is a double tap. |
| `play: "fri"` | Until the end of that house day, at 19:00 of each day, every turn that is `today` is marked done by its owner. Other turns are left alone. The clock then stands at 03:59 the next morning. |
| `raw: {...}` | Only for the quality area: an HTTP request written out. The shape is described at the top of `quality.yaml`. |

## Names

- **People:** `sara`, `nima`, `arash`, `mina`, `omid` stand for سارا، نیما، آرش، مینا، امید. `reza` (رضا) is a sixth person for a full house. Each has their own browser. Anywhere an id is expected, the name can be used.
- **Values from the view:** `code: house.invite_code` means the current value at that path in the view of the person sending it, or of the first member in the scenario if they are not one. In `together`, values are read before anything is sent.
- **Chores:** a ready-made chore is named by its icon, such as `dishes`. Others get a name with `call`, which keeps working after a suggested chore exists. `no-such-id` stands for an id that does not exist.
- **Turns:** `dishes@mon` is the dishes turn made for Monday of week 1. `dishes@mon+1` is the same in week 2.
- **Changes:** named with `call`, or by their chore, such as `changes.windows`.
- **Lists in a view** can be addressed by name: `chores.dishes.type`, `house.members.sara.colour`, `turns.dishes@mon.state`, `recap.lines.sara.key`, `draft.owners.toilet`. Every list can also be addressed by position, such as `news.0.key`.

## Time

Week 1 begins on Saturday 2026-12-26. `"mon 19:00"` is Monday 2026-12-28 at 19:00, `"mon+1 19:00"` is one week later. The day name is the calendar day, so `"tue 01:00"` still belongs to Monday's house day (BASE-1).

## Expected values

| Written as | Passes when the value |
|---|---|
| `done`, `3`, `null`, `[a, b]` | is exactly this. Lists compare in order. |
| `{has: x}`, `{lacks: x}` | is a list that contains x, or does not |
| `{count: 3}` | is a list of 3 |
| `{one_of: [a, b]}` | is one of these |
| `{not: x}` | is anything else |
| `{length: 8}` | is a text of 8 characters |
| `{at_least: 3}`, `{at_most: 5}` | is a number in this range |
| `absent` | does not exist, for example a turn that is no longer in the view |

## Screen scenarios

Files that begin with `screens` run in a browser at 390 × 844. They use the steps above to prepare, and these to act. Texts are given by their key in `copy.fa.yaml`, so they survive a change of wording. Names, dates and numbers that have no key are written as `{text: زباله}`.

A text matches when it is part of what is visible, of the content of a field, or of a name for screen readers. Invisible direction marks are ignored. While a panel is open, only the panel counts as visible. Every check waits up to 10 seconds before it fails.

| Step | Meaning |
|---|---|
| `as: sara, open: /` | Open this address in that person's browser. A path such as `house.invite_code` in it is replaced by its value. |
| `tap: week.done` | Tap the button, link or option with this text. `{key: rate.value, n: 4}` fills in values. |
| `fill: {create.name: سارا}` | Type into the field with this label |
| `slide: {guess.title: 60}` | Set a slider |
| `..., within: dishes` | For any of these steps: look only at the part about this chore, person, turn or item, or under this text |
| `shows: [week.nothing, {key: week.your_turn_tonight, name: سارا}]` | All of these are visible |
| `hides: [guess.private]` | None of these are visible |
| `enabled: x`, `disabled: x` | The button with this text can, or cannot, be tapped |
| `offline: true` | Cut or restore this browser's connection |
| `size: [360, 640]` | Change the window |
| `check: accessibility` | The automatic accessibility check finds nothing on this screen |
| `check: download`, `quick_return`, `own_server`, `installable` | Described at the top of `screens-quality.yaml` |
| `check: keyboard` | Pressing Tab goes through this screen, and nothing that gets the focus is hidden behind something else |
| `check: fits` | Nothing is cut off or overlaps, and the page does not scroll sideways |

Numbers from the rate screen use the key `rate.value`, whose text is the number itself in Persian digits.

## Split vectors

`split-vectors.yaml` tests the calculation alone, without the API. Each vector gives the inputs and the only right answer. A vector that takes longer than 2 seconds fails (SPLIT-11). The file is made by `docs/research/split-simulation.js` and is not edited by hand.

## What scenarios cannot show

These are checked by reading the code in the review of the area: equal chances when drawing a card (WEEK-18), secure random values (QUAL-7), the waiting text on a slow connection (SCREEN-4), the undo button leaving after 10 seconds (SCREEN-20), and pictures (QUAL-15).

## The runner must prove itself

- It fails if a file has no scenarios, if a step or path is unknown, or if the number of scenarios it ran differs from the number `./check specs` counts.
- Before the code of an area exists, every scenario of that area must fail.
