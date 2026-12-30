# The shared room, thanks and the weekly recap

## The room

- **GAME-1** Every turn marked done moves one shared bar by 1, whatever its type and whoever did it. Undoing moves it back by 1, but never below 0 and never past an item that has already arrived.
- **GAME-2** When the bar reaches 16, the next item arrives in the room, the bar starts again at 0, and every member gets news about it.
- **GAME-3** The items, in order: `rug`, `shelf`, `lamp`, `plant`, `frame`, `samovar`, `tea`. The tea glass needs the shelf.
- **GAME-4** The next item is already known while the bar fills. Members take turns choosing it with `chooseItem`, in joining order, one item each. Until they choose, it is the first one in the list that is still missing and allowed. The chooser can change it until it arrives. Someone else gets `not_yours`. An item that is already there, or the tea glass without the shelf, gives `not_possible`. The view lists every missing item with what it still needs: the shelf, or else plus. If the chooser leaves, the next member chooses. If the chosen item stops being allowed, the first missing and allowed one takes its place.
- **GAME-5** Nothing in the room is ever taken away. A missed turn does not move the bar.
- **GAME-6** When all seven items are there, the bar stops at 0 and the room is complete. In a free house the bar also stops when only items that need plus are left. Then `next` is null, the room is not complete, and the bar goes on after buying plus.

## Thanks

- **GAME-7** `sendThanks` thanks a member for a done turn, or for their line in the recap. A done turn can be thanked for as long as the view shows it. Otherwise it gives `not_possible`. Nobody can thank themselves (`bad_input`), and each person can thank once for each turn or line.
- **GAME-8** The person thanked gets news with the name of who thanked them. Nobody else sees it, and no number of thanks appears anywhere.

## The recap

- **GAME-9** From the start of a week until its end, the house can see a recap of the week before: how many turns were done together. The first recap comes after the first week.
- **GAME-10** Below that is one line for each active member who was active in that week, in joining order. It uses the first line that is true for them:

| Key | When |
|---|---|
| `rescue` | They took over a member's turn and did it. A free turn of someone who left does not count. Names the person helped, for the first such turn. |
| `for_everyone` | They did an `own` chore for everyone |
| `did_chore` | They did a `turn` or `split` chore. Names the first one in chore order, `turn` chores first. |
| `did_daily` | They did a `daily` chore. Names the first one in chore order. |

- **GAME-11** If any of these members did nothing that week, there are no lines for anyone. Only the shared number is shown.
- **GAME-12** Late work counts in the recap of the week the turn was made for, if it was done before that week ended. Work done after that only counts for credit and the room.
- **GAME-13** Rankings, points per person, counts of missed turns and comparisons between people do not exist anywhere in the app or the API, except a member's own running total (SPLIT-12).

## News

- **GAME-14** News is a private list, newest first. News made at the same moment keeps the order of the list in `api.yaml`. Each item has a key from `copy.fa.yaml` and its values. `seenNews` removes one. News older than 7 days disappears.
