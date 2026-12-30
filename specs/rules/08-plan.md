# Free time and payment

Payment is pretend in this version. No money moves and no payment data is asked for.

- **PLAN-1** A new house has everything for 30 days, counted from the moment it was created. This is its `trial`.
- **PLAN-2** After that the house is `free`. A house in `trial` or `plus` **has everything**. A `free` house has these limits:

| | Has everything | Free |
|---|---|---|
| Chores | Up to 20 | Up to 6 |
| Make-up cards | Own texts | The ready-made ones |
| Room items | All seven | `rug`, `shelf`, `lamp`, `plant` |

- **PLAN-3** Nothing is taken away when a house becomes free. Chores beyond 6, own card texts and items in the room stay and keep working. Only adding a chore, changing the cards and getting further items stop, and give `needs_plus`. The ready-made list (CHORE-4) can always be used.
- **PLAN-4** Fair splitting, ratings, rotation, reminders, make-up cards and the recap are never limited.
- **PLAN-5** One purchase covers the whole house. `buyPlus` takes `month` (30 days, 99,000 toman) or `season` (90 days, 249,000 toman).
- **PLAN-6** `buyPlus` records the choice, says that it is free for now, and makes the house `plus` for that time, at once. Time is added after whatever the house still has, trial included.
- **PLAN-7** Everyone in the house sees the current plan and its last day: the house day in which the time runs out. A free house has none. A house that has not bought plus gets news about the end of the trial, once for each member, when the third day before the last day begins.
