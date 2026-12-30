# Demo mode

A sample house that one person can play through on one device.

- **DEMO-1** `createDemo` makes a private sample house for this visitor. It has the members سارا، نیما and آرش, the house name «خونه‌ی سپیدار» and the cat «کوکو». The visitor begins as سارا. Two visitors never share a sample house.
- **DEMO-2** It begins at one of two points:

| Start | The house |
|---|---|
| `story` | Setup, roommates list, eating together. Everyone is here. نیما has guessed 45 and آرش 35, and both have rated. سارا has not guessed or rated. |
| `running` | Living since a Sunday, five weeks and one day before the Monday on which it begins. Same chores and ratings as `story`, accepted without swaps, and every turn before today was done on time by its owner. By the normal rules this gives: four items in the room, the bar at 12 of 16, and tonight's dishes for سارا. The plan is `plus` with 60 days left. All news has been seen, so the list is empty. |

Ratings, in this order: toilet, vacuuming, trash, groceries, kitchen, dusting. سارا 5, 2, 3, 4, 4, 1. نیما 4, 4, 1, 3, 2, 3. آرش 4, 3, 2, 5, 3, 5. In `story`, سارا has none yet.

- **DEMO-3** `actAs` switches to another member of the sample house. From then on the visitor sees and does exactly what that person could.
- **DEMO-4** A sample house has its own clock. It starts at the real time, except that `running` starts at 19:00 on the Monday of the current house week. From there it runs on at normal speed. `skipDay` moves it to 09:00 on the next house day, and `skipWeek` to Saturday 09:00 of the next week. Everything in between happens as BASE-3 says.
- **DEMO-5** `skipWeek` first marks every unfinished turn, open ones included, done by its owner, so that the next week has something to show. `skipDay` marks nothing.
- **DEMO-6** `restartDemo` puts the house back to `story` or `running`, as new.
- **DEMO-7** These commands work only in a sample house. Elsewhere they give `not_in_demo`. A sample house cannot be joined by invite.
- **DEMO-8** Demo controls sit in their own bar outside the app frame. The app inside looks exactly like a real house.
- **DEMO-9** A sample house that has had no command and no view for 7 days of real time is deleted.
