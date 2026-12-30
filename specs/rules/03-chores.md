# Chores

## What a chore is

- **CHORE-1** A chore has a name, an icon, a type and days of the week. Names are unique in the house (`name_taken`). A house has at most 20 chores, and at most 10 of types `turn` and `split` together. More gives `limit`. A chore that is suggested but not yet started already counts for names and limits.

| Type | Answer to «کی انجامش بده؟» | Days | Who does it |
|---|---|---|---|
| `daily` | هر روز یک نفر | Always all 7 | The next person in order, every day (WEEK-2) |
| `turn` | نوبت همه | Exactly 1 | One person for the week. Nobody again until everyone has done it (SPLIT-3). |
| `split` | اپ تقسیم کنه | 1 to 3 | One person for the week, never more than two weeks in a row (SPLIT-4) |
| `own` | هر کس مال خودش | None | Everyone for themselves. The app stays quiet. |

A wrong number of days gives `bad_input`, and so do any days for `daily` and `own`. If a chore needs days and none are given, or its new type needs another number of days, one day is picked as in CHORE-6.

- **CHORE-2** Icons are: `dishes`, `cooking`, `toilet`, `vacuuming`, `trash`, `groceries`, `kitchen`, `dusting`, `ironing`, `laundry`, `other`.
- **CHORE-3** Chore order is the order in which chores were added. It is used wherever a list of chores needs an order.

## The ready-made list

- **CHORE-4** In setup, `startChores` fills the list from a template and one answer: do you usually eat together? Using it again replaces the whole list. After `finishChores` it gives `not_possible`.

| Order | Name | Icon | Type | Days | Roommates | Couple |
|---|---|---|---|---|---|---|
| 1 | ظرف‌ها | dishes | `daily` if you eat together, else `own` | all / none | Yes | Yes |
| 2 | آشپزی | cooking | `daily` | all | No | Only if you eat together |
| 3 | سرویس بهداشتی | toilet | `turn` | Thursday | Yes | Yes |
| 4 | جاروبرقی | vacuuming | `split` | Friday | Yes | Yes |
| 5 | زباله | trash | `split` | Saturday, Monday, Wednesday | Yes | Yes |
| 6 | خرید | groceries | `split` | Tuesday | Yes | Yes |
| 7 | آشپزخونه | kitchen | `split` | Wednesday | Yes | Yes |
| 8 | گردگیری | dusting | `split` | Friday | Yes | No |
| 9 | اتو | ironing | `own` | none | Yes | Yes |
| 10 | لباس‌شویی | laundry | `own` | none | No | Yes |

- **CHORE-5** `finishChores` says the list is ready. It needs at least one chore of type `daily`, `turn` or `split`, otherwise `need_chore`. After that, during setup, removing or changing the last such chore gives `need_chore` too.

## Adding, editing, removing

- **CHORE-6** `addChore` needs only a name. It can carry my rating, which is ignored for types other than `turn` and `split`, here and in `editChore` and `answerChange`. Without other answers the icon is `other`, the type is `split`, and it happens once a week on the day that has the fewest chores of types `turn` and `split`. On a tie, the earliest day of the week wins, starting from Saturday.
- **CHORE-7** During setup, any member can add, edit and remove chores, and it applies at once. If the list of `turn` and `split` chores changes after a draft was made, the draft disappears, and a new one is made once everyone has rated all chores in the list.
- **CHORE-8** In a living house, a change of name, icon or which day applies at once. Old and new days are paired in week order. A turn of today or later that is not done moves to its new day if that is today or later. Otherwise it stays where it is. An edit that also changes the type or the number of days is one change that everyone must accept.
- **CHORE-9** In a living house, adding, removing, or changing the type or the number of days changes the deal. It becomes a change that everyone must accept.
- **CHORE-10** A chore can have one change at a time, from the suggestion until it starts. Until then, every edit or removal of that chore gives `busy`.
- **CHORE-11** A chore that is removed has no turns from the week the change starts. An offered turn of the day before then does not move on (WEEK-12), it disappears without news. Work already done still counts.

## Changes that need everyone

- **CHORE-12** A change is accepted when every active member has said yes with `answerChange`. The person who suggested it has already said yes. Everyone can see who suggested it and who has said yes, but not who hasn't.
- **CHORE-13** An accepted chore change starts with the next week. Until then the current agreement continues, and the change stays in the view as `accepted`. Everyone gets news when it is accepted.
- **CHORE-14** One no ends the change. Everyone gets the news that it was not accepted, without who said no.
- **CHORE-15** The person who suggested a change can take it back with `withdrawChange` until it is accepted. After that it gives `not_possible`, and so does a no from anyone.
- **CHORE-16** A yes to adding a `turn` or `split` chore, or to changing a chore into one, can carry that person's rating. Without it, the rating is 3. A person can change it later (SETUP-6).
- **CHORE-17** A change waits as long as it needs to. If a member leaves, their answer is no longer needed. If a new member becomes active, theirs is. If the person who suggested it leaves, an open change ends without news, and an accepted one goes on with nobody as `by`.
