# The week

## Turns

- **WEEK-1** At the start of each week, the app makes one turn for every day of every `daily`, `turn` and `split` chore. In the first week it makes them only for today and later days. `own` chores have no turns.
- **WEEK-2** **Daily order.** The first `daily` chore starts with the first member in joining order, the second with the second, and so on, starting again after the last member. Every day the chore moves to the next member. The order runs on across weeks, so an extra day falls on someone else each week. It starts on the first day the chore exists. Swaps and moved turns do not shift the order. When members change, it continues with the next person after the last one in the order.
- **WEEK-3** A turn has one of these states:

| State | Meaning |
|---|---|
| `planned` | Its day has not come |
| `today` | It is for today and not done |
| `offered` | The owner can't today, and others can take it |
| `done` | Done, with who and when |
| `open` | Its day has passed and it is not done |

A view shows this week's turns, plus earlier ones that are open, were moved into this week or were marked done today, sorted by day and then chore order. In a turn, `can` lists every command about it that would succeed for me now.

## Doing it

- **WEEK-4** `markDone` works for the owner, when the turn is `today`, `offered` or `open`. Someone else gets `not_yours`.
- **WEEK-5** A turn cannot be marked done before its day (`too_early`).
- **WEEK-6** Everyone sees who marked a turn done and when. A late one looks like any other.
- **WEEK-7** `undoDone` takes it back. It works for the person who marked it, until the end of the house day in which they did. After that it gives `not_possible`. The turn gets back the state it had, with its card if it had one. Credit, the turn round (SPLIT-3) and room progress go back as well.

## "I can't today"

- **WEEK-8** `cantToday` works for the owner of a turn that is `today`. The turn becomes `offered`. The others see the chore and that it needs someone, without the owner's name. It gives `not_possible` for a turn that is still planned or was already moved or taken over.
- **WEEK-9** `takeTurn` lets another active member take an offered turn until its day ends. The owner gets `not_possible`. They become its owner. Both see it: the first owner gets news with the helper's name.
- **WEEK-10** Taking a `daily` turn is a swap. The helper's next turn of that chore after today goes to the first owner, even if it is in a later week. If one of them leaves or the chore stops being `daily` before that, the swap is forgotten and a turn that was already exchanged goes back to the helper. When several swaps are forgotten at once, the newest goes back first.
- **WEEK-11** Taking a `turn` or `split` turn gives the helper the credit, by the helper's own points.
- **WEEK-12** If nobody has taken an offered turn when its day ends, it moves to the next day with the same owner, and becomes a normal turn again. This happens once per turn. The owner gets news about it.

## Doing an "each their own" chore for everyone

- **WEEK-13** `doForEveryone` records that I did an `own` chore for the whole house today. It makes a done turn under my name. It works once a week per chore for the whole house, then gives `not_possible`. It can be undone like any other turn. Then the turn is gone and the chore can be done for everyone again. For a chore that is not `own` it gives `bad_input`.
- **WEEK-14** If the same person does the same `own` chore for everyone in two weeks in a row, every member gets news asking whether it should become everyone's turn. The news names nobody and comes at most once per chore.

## Reminders and unfinished turns

- **WEEK-15** From 20:00 until the day ends, a member with a turn that is still `today` sees a private reminder from the cat. It covers all their turns for today, except ones they took over from someone today, in chore order.
- **WEEK-16** When a day ends, its unfinished turns become `open`. Housemates see the chore and the day, but not whose it was. The owner sees that it is theirs.
- **WEEK-17** An open turn has three ways out: the owner marks it done, the owner draws a make-up card, or nothing happens and it disappears three days after it became open. No list or count of missed turns exists anywhere.

## Make-up cards

- **WEEK-18** `drawCard` gives the owner of an open turn one random card from the house's cards. Every card has the same chance, except that the last card this person drew is left out. One card per turn: a second draw gives `not_possible`.
- **WEEK-19** Only the owner sees the card. For the others the turn is still `open` and disappears after the usual three days, so they cannot tell that a card was drawn. With a card, the turn stays for exactly 7 days from the moment of the draw.
- **WEEK-20** `finishCard` makes the turn disappear for everyone. It gives no credit and no room progress. The owner can also still mark the chore itself done, and then the card is gone.
- **WEEK-21** A house starts with these cards: «دسر جمعه با تو», «چای عصر با تو», «یه نوبت ظرف اضافه», «صبحونه‌ی جمعه با تو», «انتخاب فیلم با بقیه», «یه بغل نون تازه». `setCards` replaces them with 3 to 12 different texts, at once, for a house with everything (PLAN-2).
