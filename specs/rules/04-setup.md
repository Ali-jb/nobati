# Setup: from an empty house to an agreement

## What to do next

- **SETUP-1** The view tells each member their next step. The first line that is true decides:

| Step | When |
|---|---|
| `home` | The house is living and I am active |
| `chores` | The chore list is not finished |
| `invite` | I created the house, and nobody has said `everyoneIsHere` |
| `guess` | The total is not ready and I have not guessed |
| `total` | The total is ready and I have not seen it |
| `rate` | One of the chores to rate has no rating from me |
| `wait` | Someone has not finished guessing or rating, or the house is still open to new people |
| `agree` | There is a draft |

If the creator leaves during setup, the person who joined next counts as the creator. An arriving member (HOUSE-12) only goes through `rate`, `wait` and `agree`, where `wait` means that they have accepted the draft and it has not started. Active members of a living house stay on `home` and find the draft there (SCREEN-34).

## Guessing

- **SETUP-2** `guess` takes a percentage from 0 to 100 in steps of 5: how much of the housework I think I do. It can be changed until the total is ready, then it gives `not_possible`.
- **SETUP-3** The total is the sum of all guesses. It is ready when `everyoneIsHere` is true and every member has guessed. Before that, nobody sees any number but their own.
- **SETUP-4** Once ready, the total is final. Joining or leaving does not change it, because the difference would give away one person's guess. Someone who joins later during setup is not asked to guess and starts with the total. The view says how many people the total is from.
- **SETUP-5** `seenTotal` moves me on from the total.

## Rating

- **SETUP-6** `rate` gives a chore of type `turn` or `split` a number from 1 (easy for me) to 5 (I hate it). It is about that chore for a whole week, however many days it has. Rating other types gives `bad_input`. In a living house I can change my ratings at any time. It affects only later splits.

## Agreeing

- **SETUP-7** The draft exists while `everyoneIsHere` is true, the total is ready and every member has rated every chore that needs it. Whenever it is made again, all acceptances are cleared. It gives each `turn` and `split` chore to one person, using [the split](05-split.md) with no history.
- **SETUP-8** A house without `turn` or `split` chores skips rating, and its draft is empty. It still has to be accepted.
- **SETUP-9** If someone changes a rating while the draft is open, the draft stays as it is.
- **SETUP-10** `acceptSplit` says yes to the draft. Everyone sees who has accepted, never who has not.
- **SETUP-11** `swapDraft` takes two chores that belong to different people and exchanges their owners. If both belong to one person, or one is not of type `turn` or `split`, it gives `bad_input`. Every swap clears all acceptances, including the swapper's own. After a swap or a new draft, `draft.changed` is true for each member until they accept.
- **SETUP-12** When the last member accepts, the house becomes living at that moment. Turns are made for today and the rest of the week (WEEK-1), and the draft decides who has which chore in this first week.
