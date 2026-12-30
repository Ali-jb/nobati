# The split

How the app decides who gets which `turn` and `split` chore in a week. It is one calculation with a fixed answer, so every build gives the same result. Test vectors are in `scenarios/split-vectors.yaml`. All numbers are whole numbers. "Rounded" means to the nearest whole number, with halves going up.

- **SPLIT-1** The calculation runs at the start of every week in a living house, and when a draft is made. It covers all chores of type `turn` and `split`, in chore order, and all active members, in joining order. A move-in draft also covers the arriving member (HOUSE-13), and in the week it starts, the draft is used and nothing is calculated.
- **SPLIT-2** **Points.** For each person, a chore's points are `rating × 10000 ÷ sum of that person's ratings` over these chores, rounded. A missing rating counts as 3. So rating everything 5 brings no advantage.
- **SPLIT-3** **Turn rule.** For a `turn` chore the app keeps a round: the people who have done it since the round began. Someone enters the round by marking a turn of that chore done, their own or one they took over. Once everyone who is active is in the round, a new empty round begins, also when that happens because someone left. People in the round cannot get the chore. Ignoring a turn does not count as having had it.
- **SPLIT-4** **Two-week rule.** Someone who was given a `split` chore in both of the last two weeks cannot get it this week. What counts is who the split gave it to, not who did it.
- **SPLIT-5** **Running total.** A person's running total is their credit from the last three weeks. The app looks at that total plus the points of the chores they would get.
- **SPLIT-6** **Choice.** Of all allowed ways to give out the chores, take the one where:
  1. the highest total is lowest; if equal, the second highest total is lowest, and so on down;
  2. then the sum of this week's points is lowest;
  3. then the list of owners, written as joining numbers in chore order, comes first in number order.
- **SPLIT-7** **Credit.** Marking a turn done gives credit in the week for which the turn was made, even if it is done later. For a `turn` or `split` chore, a person's credit for a week is `their points × turns they did ÷ turns made that week`, rounded. A chore without turns in a week gives no credit. Points are those used in that week's split. `daily` chores give no credit, because the calendar already shares them.
- **SPLIT-8** Doing an `own` chore for everyone (WEEK-13) gives credit of `10000 ÷ number of turn and split chores that week`, rounded. In a week without such chores it gives none.
- **SPLIT-9** For weeks before a member became active, their credit counts as the average credit in that week of the present members who were active then, rounded, or 0 if there are none. A new person therefore does not have to catch up.
- **SPLIT-10** Unfinished turns give no credit, so the next split naturally gives that person more. The app never says so.
- **SPLIT-11** The calculation takes at most 2 seconds for 10 chores and 5 people.
- **SPLIT-12** **Balance.** Each member sees their own running total as a percentage of an equal share, rounded. An equal share is the average running total of all active members over the last three finished weeks, rounded. It is not shown before the first week has finished or when the equal share is 0. It is also not shown unless at least three of the present members were active in every one of those weeks, because it would give away someone else's. So a house of two never sees it. The house sees one word. It is `uneven` when, over the last three finished weeks, the highest total is more than 1.3 times the lowest, and `balanced` otherwise. With fewer than two finished weeks it is always `balanced`.
