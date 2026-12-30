# House and people

## Starting a house

- **HOUSE-1** `createHouse` makes a house with a name, a cat name and its first member. An empty cat name becomes «کوکو», here and in `editHouse`. The house begins in setup with no chores.
- **HOUSE-2** The person who creates or joins a house is remembered on that device with a secret that cannot be guessed. There is no login screen. A device belongs to one house: creating a house, joining one, using a move code or opening a sample house gives `not_possible` on a device that is already in a real house. A device in a sample house simply leaves it.
- **HOUSE-3** A member's colour is the first one in this list that no current member has: teal, night, peach, glow, leaf. The avatar is the first letter of the name on that colour.
- **HOUSE-4** Names are unique inside a house. A second «سارا» gets `name_taken`.
- **HOUSE-5** A house has at most 5 members, arriving ones included. The sixth gets `house_full`, also while someone is arriving.

## Inviting

- **HOUSE-6** Every house has one invite code. Anyone with it can see a preview: the house name, the cat name, how many people are in and whether it is full. Nothing else.
- **HOUSE-7** `joinHouse` with the code and a name adds a member. An unknown or replaced code gives `bad_link`.
- **HOUSE-8** `newInvite` replaces the code. The old one stops working at once.
- **HOUSE-9** During setup, `everyoneIsHere` says that nobody else is coming. Any member may do it. It needs at least 2 members, otherwise `need_two`. If someone joins later during setup, or only one member is left, the house is open again and the command is needed again.

## Editing

- **HOUSE-10** Any member can change the house name and the cat name (`editHouse`), and everyone can change their own name (`renameMe`). Changes apply at once and need no agreement.
- **HOUSE-11** `createMoveCode` gives a member a code of 8 characters to open the house as themselves in another browser, for example after installing the app. It works once, for 10 minutes, and a new code cancels the previous one. A wrong, used or old code gives `bad_link`. Both devices stay connected. A sample house belongs to one visitor, so there it gives `not_possible`.

## Moving in

- **HOUSE-12** Someone who joins a living house becomes an arriving member. They have no turns and cannot act on turns. The active members get news that someone joined. During setup there is no news at all.
- **HOUSE-13** The arriving member rates the chores that the app splits (SETUP-6). Then the house gets a **move-in change**: a draft split for next week that includes them. The draft is calculated like the split at the start of that week (SPLIT-1), counting the arriving member as active and every turn of this week that is not done yet, open ones included, as done by its owner, for what its chore is this week. Turns without an owner do not count.
- **HOUSE-14** Every active member and the arriving member must accept it with `acceptSplit`. Anyone among them can swap in the draft (SETUP-11). The arriving member becomes active at the start of the week after the last acceptance, and the accepted draft decides that week's owners. If a member leaves or a chore change is accepted before then, the draft is made again.
- **HOUSE-15** If a week starts before everyone has accepted, the draft is made again for the following week and all acceptances are cleared. The house goes on with its current members.
- **HOUSE-16** Only one person can be arriving at a time. Until then others get `busy`.

## Moving out

- **HOUSE-17** `leaveHouse` works at once and needs nobody's permission. The person's device forgets the house, and their ratings, guess and news are deleted. Turns they already did stay in the house's counts, under their name. The others get news in a living house.
- **HOUSE-18** When an active member leaves, their unfinished turns for today and the rest of this week become free: status `offered` without an owner. Any active member can take one until its day ends, also before its day comes. Taking one is not a swap (WEEK-10). If nobody does, it disappears without a trace. Their turns from earlier days disappear at once.
- **HOUSE-19** From the next week, the app splits the work among those who remain. No acceptance is needed, because the agreement itself has not changed.
- **HOUSE-20** `proposeRemoval` asks to remove another member. It is a change (CHORE-12) that needs a yes from everyone except that person, who can see it too. It takes effect at once after the last yes, as if they had left. Without at least one other active member to say yes, as in a house of two, it gives `not_possible`. Removing yourself gives `bad_input`. If members leave until nobody but the two of them is active, it ends without news. Only one removal can be open at a time, otherwise `busy`. A no gives everyone except that person the news.
- **HOUSE-21** If someone leaves or is removed during setup, their guess, ratings and acceptance disappear. The remaining steps count only the people still there. An existing draft is made again. If only one person is left, all guesses and the total are cleared.
- **HOUSE-22** If one active member is left in a living house, that person keeps their turns until the week ends. If someone is arriving and the draft is accepted, the next week starts with both. Otherwise the house goes back to setup when the week ends. Its finished chore list, room, plan and ratings are kept. Guesses, the total, unfinished turns, open changes and the history of the split are cleared, and an arriving person becomes an ordinary member. The house is open to new people again (HOUSE-9).
- **HOUSE-23** When the last member leaves, the house and all its data are deleted, and its invite code gives `bad_link`.
