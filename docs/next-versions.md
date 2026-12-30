# For the next versions

What we know is weak in the demo, and what we could do about it. The founder decided on 2026-12-30 that the demo is good enough without these. Nothing here is a rule yet: when one is chosen, it starts in `specs/` like every change.

Start with **1, 2 and 7**. They matter most in daily use.

## Missed chores

Today an unfinished turn stays open for three days without a name, and then disappears ([WEEK-16 to 21](../specs/rules/06-week.md)). There is no penalty.

| # | What is weak | Idea |
|---|---|---|
| 1 | **Missed dishes pile up for the next person.** Sara skips Saturday, Sunday is Nima's, and in real life Nima washes both days' dishes. The app does not see this. | The turn carries over: Sunday is Sara's too, and everyone after her moves one day. Only once in a row, so a chore never gets stuck with one person. Others can then tell that she missed a day. |
| 2 | **After «امروز نمی‌تونم» with no taker, one sink has two turns.** On Sunday both Sara's moved turn and Nima's own turn are there. | The same rule solves it: only Sara's turn remains on Sunday, and Nima moves to Monday. |
| 3 | **Someone who never does a daily chore loses nothing.** For `turn` and `split` chores, missed work leads to more work in the next split. Daily chores have no such balance, and «امروز نمی‌تونم» can be used every time. | Idea 1 helps. If it is not enough, let daily chores count in the balance too. |
| 4 | **Only the owner can mark a turn done.** Someone who does it for them, without having taken it over, gets no credit. | "I did it instead": the helper gets the credit, and for daily chores the owner's next turn in return, as in WEEK-10. |
| 5 | **Make-up cards rest on trust.** The app cannot know whether someone really made tea. The card «یه نوبت ظرف اضافه» does not add a turn to the plan. | Let this card really take over someone's next dishes turn, or replace it with another one. |
| 6 | **A finished card can be noticed.** The open turn disappears before its three days are over, so housemates can guess that a card was used. | Keep showing it to the others until the three days are over. |

**Penalties we looked at**

| Option | Decision |
|---|---|
| The turn carries over | Recommended first (1) |
| The turn is owed to whoever did it | Second, if real houses ask for it (4) |
| A make-up card is required | No: it becomes a punishment, and people can just tap "done" |
| The shared room loses progress | No: it punishes those who did their part |
| Missed turns are counted or shown with names | No: blame is what this app avoids |
| Money into a shared jar | No: it starts fights about money and needs real payments |

## Hard to understand

| # | What is weak | Idea |
|---|---|---|
| 7 | **The app never explains what happens to a chore that is not done.** The founder had to ask about moved turns, the three days and the cards. New users will too. | A short panel «اگه نشد چی؟» next to a turn: do it later, let someone take it, or draw a card |
| 8 | **After accepting the split, it looks stuck.** The line «قبول کردی. بقیه هم که قبول کنن، شروع می‌کنیم.» was taken for a button, and only «عوض کنیم» can be pressed. | Say how many more people must accept, as a number and without names, and make it look like a message |
| 9 | **«عوض کنیم» clears everyone's acceptance**, and the button does not say so. | One line in the swap panel |
| 10 | **Nobody can look around a real house alone.** It needs two people before anything opens. | Offer the sample house on the invite screen while waiting |

## Balance

| # | What is weak | Idea |
|---|---|---|
| 11 | When a third person joins a house of two, nobody sees their own balance for the first weeks, because it would give away the others' (SPLIT-12). | Say why it is hidden |

## Technical

| # | What is weak | Idea |
|---|---|---|
| 12 | Reminders show only while the app is open. | Phone notifications or SMS. See "Before a real launch" in [decisions.md](decisions.md). |
| 13 | A house that everybody abandons stays in the database forever. Only sample houses delete themselves. | Delete a house after a long time without visits, with a warning first |
| 14 | Without `MONGO_URL` the app starts anyway and keeps houses only in memory. | Refuse to start online without a database |
| 15 | The limit on wrong invite codes (QUAL-8) is tested, but not behind Darkube's own proxy. | Try it once on the live address, when nobody is joining |
| 16 | The live database is MongoDB 6.0, which gets no more updates. | Move to a newer version |

More ideas that were left out from the start are at the end of [product-spec.md](product-spec.md), and the postponed rebuild drill is in the [build plan](engineering/plan.md).
