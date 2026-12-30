# Nobati product spec

Status: agreed on 2026-12-30. This document says what the product is and why. The exact behaviour is defined in the [specs](../specs/README.md), and they win when the two differ. Working name: **نوبتی (Nobati)**. An existing booking app uses it, so it must be reconsidered before any public launch.

## 1. What it is

A Persian web app that helps people who live together agree on who does which chore, and then keeps that agreement for them.

- **For:** adults of about 18 to 35 in homes of 2 to 5 people: roommates, friends, young couples. Children are not members.
- **Where:** users inside Iran. People outside are not blocked.
- **This version:** a demo that shows the full story on one device. Payment, SMS and login codes are pretend.
- **Assumption:** everyone in the house has agreed to use the app. Persuading unwilling housemates is not something the app solves.

## 2. Principles

Use these to settle any decision that this spec does not cover.

1. **The app suggests, people decide.** No split starts until everyone accepts it.
2. **The app does the reminding.** No housemate has to chase another.
3. **Every chore can be done by everyone.** No chore belongs to a gender or a person by default, and the app never suggests otherwise.
4. **The house plays as one team.** Rewards belong to the house. Nobody is ranked.
5. **Nothing is lost.** No negative points, no broken streaks, no list of someone's misses.
6. **Easy to change.** The house can edit its chores at any time, not only at the start.
7. **Simple first.** One main action per screen. Extra options appear only when someone needs them. When a feature and simplicity conflict, simplicity wins.

## 3. Words we use

| English | In the app | Meaning |
|---|---|---|
| Housemate | هم‌خونه | Any member. Works for roommates and couples. |
| Chore | کار | Something the house does repeatedly |
| Chore type | Never named. The app asks «کی انجامش بده؟» | The set of rules a chore follows |
| Rating | — | How much a person minds a chore, 1 to 5. Private. |
| Agreement | توافق | The chores and rules that everyone accepted |
| Running total | — | The work a person has completed recently, weighted by their own ratings |
| Thanks | دمت گرم | One-tap appreciation |
| Make-up card | کارت جبران | A light way to make up for a missed chore |

## 4. Chore types

A chore is a name, an icon, how often it happens, and **one type**. The type alone decides how the chore behaves, so any chore can use any type, and a new type can be added later without changing the others.

People never see the word "type". The app asks «کی انجامش بده؟» ("Who should do it?") and offers four answers, with a sensible one already chosen.

| Type | Answer in the app | Who does it | Suggested for |
|---|---|---|---|
| **Daily turn** | هر روز یک نفر | A named person for each day, in a fixed order. Uneven extra days move to someone else each week. | Cooking; dishes if the house eats together |
| **Everyone's turn** | نوبت همه | Weekly. Nobody gets it again until every housemate has had it. | Toilet |
| **App splits it** | اپ تقسیم کنه | Weekly. Whoever it burdens least, but never the same person more than two weeks in a row. | Vacuuming, trash, groceries, kitchen, dusting |
| **Each their own** | هر کس مال خودش | Everyone, for themselves | Ironing, laundry; dishes if people eat separately |

### Each their own
- Nobody else depends on these chores, so the app stays quiet: no "still open" for the house, no make-up card, and no effect on the balance.
- One extra button: **"I'll do everyone's this time"** («این بار مال همه با من»). It counts as one average chore in that person's running total, and the others can send thanks.
- Only the person doing the work can offer. There is no button to ask someone else to do yours.
- **Build last, if time allows:** if the same person does everyone's twice in a row, the app asks the whole house, without naming anyone, whether to change the chore to "Everyone's turn". This stops a favour from quietly becoming one person's job.

## 5. How the split is calculated

1. Each person's ratings are scaled to the same total of 100. Rating everything 5 therefore gives no advantage.
2. The app removes options that break a chore type's rule.
3. From what is left, it picks the split where the most burdened person's running total is as small as possible. The running total covers the last three weeks plus the new one.
4. If options tie, it picks the one with the least total burden.

Only "Everyone's turn" and "App splits it" chores go through this calculation. Daily turns are shared by the calendar, and "Each their own" chores have nothing to split.

**Tested:** 2,360 random houses of 2 to 5 people over 12 weeks, with one "Everyone's turn" chore and five "App splits it" chores, all completed ([simulation](research/split-simulation.js)). No rule was broken, and nobody's average burden was above an equal share. With two "Everyone's turn" chores, fewer than 1 house in 100 had someone above it, by 5% at most, because strict turns leave less room to balance.

## 6. Features

### 6.1 Set up a house
- **F1** A person creates a house, names it and names the house cat, then gets an invite link. The cat name «کوکو» is already filled in, so this can be skipped. Anyone can change it later in the house settings.
- **F2** They start from a ready-made list ("Roommates" or "Couple"). Each chore comes with a suggested type and frequency.
- **F3** One question sets the dishes: "Do you usually eat together?" Yes suggests a daily turn; no suggests each their own.
- **F3b** They can rename, remove or add chores before continuing. Adding one needs only a name; the app splits it unless they choose otherwise.
- **F4** Others open the link on their own phone, enter a name and are in. Their avatar is the first letter of their name on their own colour.
- **F5** Each person guesses what percentage of the housework they do. The house sees only the total, such as «۱۴۰٪», never who guessed what. In a house of two, each person can work the other's guess out, so the app says the total is shared and does not promise privacy. If the total is 100 or less, the message is a friendly variant.
- **F6** Each person rates the chores that the app splits or that everyone takes turns on, from 1 to 5. Only they can see their ratings.

### 6.2 Agree
- **F7** Once everyone has rated, the app shows a proposed split.
- **F8** Any housemate can change the draft by swapping chores. A change clears earlier acceptances.
- **F9** The agreement starts when everyone has accepted.

### 6.3 Live with it
- **F10** The home screen shows today's turn first, then the week.
- **F11** "Done" takes one tap and can be undone.
- **F12** "I can't today" asks the others. If someone takes a daily turn, the two people swap days. If someone takes a weekly chore, it counts toward their running total. If nobody can, it moves to tomorrow.
- **F13** Each new week is created automatically from the same agreement.

### 6.4 Edit chores at any time
- **F14** Any housemate can open the chore list and edit it, in week 1 or week 20.
- **F15** Small edits (name, icon, day of the week) apply at once.
- **F16** Edits that change the deal (add, remove, change type or frequency) are shown to everyone, need one tap from each person, and start next week. Until then the current agreement continues.
- **F17** A new chore that needs splitting asks each person for a rating. A missing rating counts as 3.
- **F18** A removed chore disappears from future weeks. Work already done still counts.

### 6.4b Moving in and out
- **F18b** Someone new can join a running house with the invite link. They rate the chores, and everyone accepts a split for next week that includes them.
- **F18c** Anyone can leave at once. Their remaining turns this week are free for others to take, and next week's split covers those who stay.
- **F18d** Removing someone needs a yes from everyone else.

### 6.5 Keep it honest
Cheating should take effort, but housemates should not have to police each other.
- **F19** Only the person whose turn it is, or who took the turn over, can mark it done.
- **F20** A chore cannot be marked done before its day.
- **F21** Each done mark shows the house who did it and when.
- **F22** Changing ratings only affects the next split, and scaling removes the gain from rating everything high.
- There is no photo proof and no "report" button.

## 7. When a chore is missed

This applies to every type except "Each their own".

1. **That evening:** a private reminder. Nobody else sees it.
2. **The next day:** the house sees the chore as "still open", without a name and without a "missed" label.
3. **The person then has three ways out:**
   - do it late, and the open mark disappears;
   - draw a **make-up card**, and the open mark disappears once it is done;
   - do nothing. The work is not counted, so the next split gives them more.

**Make-up cards.** The house chooses its cards in advance, for example «دسر جمعه با تو», «چای عصر با تو» or «یه نوبت ظرف اضافه». Only the person who missed the chore can draw one, so it is never a punishment that others hand out.

## 8. The game: our house

**Why it is designed this way.** One study of housework apps found that they mostly reward [individuals rather than the family as a whole](https://dl.ifip.org/hal-01758462v1). Another, of people living with a partner, found that unequal chores [stopped predicting lower satisfaction when people felt appreciated](https://news.umich.edu/u-m-study-dont-take-your-cohabitating-partner-for-granted). Research on leaderboards is mixed, so leaving them out is a judgment call that follows from principle 4.

- **G1 Shared home.** The house has an illustrated room. Every completed chore moves one shared progress bar.
- **G2 Unlocks.** A full bar unlocks an item such as a plant, lamp, rug or samovar. The cat is there from the first day. Housemates take turns choosing it.
- **G3 It never goes backwards.** A bad week only means slower progress.
- **G4 Thanks.** After a chore is done, or when someone does everyone's, others can send «دمت گرم» with one tap. There are only positive presets and no free text.
- **G4b The cat.** The house has one cat, named by its people. It delivers reminders, fills empty screens and celebrates with the house. It never judges, never looks disappointed and never mentions who missed something.
- **G5 Rescue.** Taking a chore from someone who can't do it earns a small "rescue" moment in the weekly recap.
- **G6 Weekly recap.** Shows what the house did together and one true, positive line for each person. If someone did nothing, it shows only the house result.

**Never in the product:** rankings, scores per person, negative points, a count of misses, shaming notifications, or comparisons between women and men.

**Who sees what**

| Information | Me | Housemates |
|---|---|---|
| My ratings | Yes | Never |
| My guess | Yes | Never shown, but in a house of two the total gives it away |
| My running total | Yes | No; they see only "balanced" or "a bit uneven" |
| Schedule and done marks | Yes | Yes |
| My reminders | Yes | Never |

## 9. Pricing in the demo

- 30 days with everything, no payment needed. Then a limited free version. One payment covers the whole house.
- **Free:** up to 6 chores, the basic room. **Plus:** up to 20 chores, custom make-up cards, all room items. Fairness features are never behind payment.
- Placeholder prices: 99,000 toman for one month, 249,000 for three.
- Tapping "buy" records the tap, then says that it is free for now.

## 10. Demo mode

- **D1** A sample house with three housemates that begins either at the guess, to play the whole story, or in its sixth week. Real houses with real phones work as well.
- **D2** A switch to act as each housemate on one device.
- **D3** "Next day" and "next week" buttons.
- **D4** Reset to the starting state.
- **D5** Demo controls look clearly separate from the product.

**Demo story:** guess and see 140% → rate → get a split, trade, accept → do today's chore and receive thanks → miss one and draw a make-up card → next week, chores rotate and the room gains an item → add a new chore.

## 11. Screens

**Setup, one step at a time:** create or join → choose chores → guess and see the total → rate → agree on the split.

**Then only three tabs:**

| Tab | Main action | Also here |
|---|---|---|
| **This week** (این هفته) | Mark today's chore done | The rest of the week, "I can't today" |
| **Our house** (خونه‌ی ما) | See the shared room grow | Weekly recap, thanks |
| **Chores** (کارها) | Add or edit a chore | House settings, pricing |

Drawings of the main screens are in the [design system](design/design-system.md#screens).

Trading, chore details, make-up cards and thanks open as small panels over these tabs, not as separate screens. Demo controls sit outside the app frame.

All screens are in Persian and right to left, with Persian numerals, the Jalali calendar and weeks starting on Saturday. They are designed for phones first, in a light theme only. The top of "This week" shows the full date, such as «دوشنبه ۷ دی», with no weekly grid.

## 12. Pretend and left out

- **Pretend in the demo:** login codes, SMS, notifications (shown inside the app), payment.
- **Left out for now:** children, expenses, shopping lists, chat, AI features, photo proof, more than one house per person.
- **Good candidates for later:** "away this week" for travel, one-time chores, more chore types, and a detailed statistics page tucked away in settings for curious users.

## 13. Risks

| Risk | What we do |
|---|---|
| Nobody outside this project has tested the idea | Treat the demo as a way to collect reactions, and interview users before real launch |
| Someone marks chores done without doing them | Section 6.5 makes it visible and a little harder. Stronger checks can wait. |
| The game feels childish to 30-year-olds | Keep it to one screen and follow the tone in the brand book |
| Approving edits feels slow | One tap each; revisit after the demo |
| Too many features make the app feel complicated | Principle 7, three tabs, and hidden types |
