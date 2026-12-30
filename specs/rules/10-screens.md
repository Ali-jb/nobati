# Screens

What each screen shows and does. Looks are in the design system, and drawn screens are in `docs/design/screens/`. Texts are keys in `copy.fa.yaml`. Everything shown comes from the view, so a screen never works something out that the view could tell it.

## Everywhere

- **SCREEN-1** The app opens on the screen for the member's `step`. Someone who is not a member sees the start screen. An invite link is `/join/<code>`. It opens the join screen, also for a visitor in a sample house, while a member of a real house just sees their own house. A button for a turn is shown only when its command is in the turn's `can`.
- **SCREEN-2** Setup steps show the back button and five progress steps: create or join (1), chores and invite (2), guess and total (3), rate (4), wait and agree (5). Back shows the previous screen without undoing anything. It skips the guess once the total is ready.
- **SCREEN-3** A failed command shows the text `error.<code>` near the button that was tapped, and the screen refreshes. Nothing typed is lost. Fields stop at the longest allowed length (BASE-8). An empty field that is needed shows its text below it, and nothing is sent: `error.form_house`, `error.form_name` or `error.form_chore`.
- **SCREEN-4** While a command is on its way its button is disabled. After one second the button shows `common.wait`.
- **SCREEN-5** Persian digits everywhere, Jalali dates, weekday names in Persian. `{date}` is like «دوشنبه ۷ دی». The percent sign stands to the left of the number. Names in one text are joined with `common.comma`, the last one with `common.and`. Lists of people who accepted or finished leave me out, use the text ending in `_one` for one person, and are hidden for nobody.

## Start, create, join

- **SCREEN-6** Start screen: the logo, the tagline, `start.create` as the main button, `start.demo` as the soft one, a line that explains how to join, and `start.move_enter`, which opens a field for a move code with the button `start.move_submit`. `start.demo` opens a sample house at `story`.
- **SCREEN-7** Create screen: house name, my name and cat name. The cat name is filled in with `ready.cat` («کوکو»), with three suggestions beside it.
- **SCREEN-8** Join screen: the house name and how many people are in it, one field for my name, and one button. If the house is full or the link is bad, it says so and offers `start.create` instead.

## Setup

- **SCREEN-9** Chores in setup: first the template and "do you usually eat together?" with nothing chosen. The second answer sends both and shows the list. Back shows the questions again, and answering them replaces the list. Each row opens the chore panel. The main button is `chores.continue`.
- **SCREEN-10** Invite screen: the link with a share button that uses the phone's own sharing or copies the link, the people who are in, and `invite.everyone` as the main button, disabled until two people are in. Until then `invite.alone` above it says why.
- **SCREEN-11** Guess screen: slider in steps of 5 that starts at 50, a house that lights up with it, and the privacy line under the title. In a house of two, the line is `guess.shared` instead of `guess.private`. After sending, the app goes straight on to the next step.
- **SCREEN-12** Total screen: the total, how many people it is from, one house for every started 100%, and the text `total.over` above 100 or `total.under` at 100 or less. It never shows who guessed what.
- **SCREEN-13** Rate screen: one chore at a time with its name, how often it happens and five choices. Nothing is chosen at first, and the button is disabled until something is. Icons of all chores below show which are done, and tapping one goes to it. The last button says `rate.finish`.
- **SCREEN-14** Wait screen: the sleeping cat, a line that the rest is on its way (`wait.text`, or `wait.arriving` for an arriving member), and who else has finished. It never says who is missing. While the house is still open to new people it also shows `invite.everyone`, as on the invite screen.
- **SCREEN-15** Agree screen: each person with their chores, below that the `daily` and `own` chores without names, who has accepted, `agree.accept` and `agree.swap`. After I have accepted, the main button becomes the line `agree.accepted_by_me`. `agree.why` opens a panel with `agree.why_text`.
- **SCREEN-16** Swap panel: pick one chore of one person, then one of another. The second list leaves out chores of the first person. Confirming swaps them. `agree.changed` shows while the draft is `changed` for me.

## This week

- **SCREEN-17** At the top: the shared room, the wordmark and today's full date.
- **SCREEN-18** Below it stands one card, the first of these that applies:
  1. my turn today: my name, the chore, `week.done` and `week.cant`. With several turns, the card shows the first and the others are in the list;
  2. my open turn from an earlier day: `week.open_title` with `week.do_late`, and `week.draw_card` or my card with `week.card_done`;
  3. a turn someone else can't do today: `week.offer_title`, the chore and `week.take`;
  4. nothing for me today: the sleeping cat and `week.nothing`.
- **SCREEN-19** My-turn text says "tonight" (`week.your_turn_tonight`) from 17:00 and "today" (`week.your_turn_today`) before that. When the view has a reminder, the cat speaks: `week.reminder`, with all chores it covers.
- **SCREEN-20** `week.done` shows `week.done_thanks` with an undo button for 10 seconds, then the next card.
- **SCREEN-21** `week.cant` opens a panel that says it is fine (`cant.text`) with `cant.ask` and `cant.never_mind`. After asking, the card says `week.asked`, and the owner can still mark the turn done.
- **SCREEN-22** The rest of the week is a list in day order: chore on one side, person and day on the other. Done and open turns have a status pill. An open turn shows no person. The list has every turn in the view except the one on the card. Tapping a row opens a panel with who did it and when, and a button for everything I `can` do with it.
- **SCREEN-23** News appears as one message from the cat between the card and the list, newest first, with a close button that removes it.
- **SCREEN-24** Drawing a card shows three cards face down. Tapping any of them turns it over and shows the text the server drew.

## Our house

- **SCREEN-25** The room with its items, the house name, and a dashed outline where the next item will stand. The bar shows `room.left` with how many turns are left, and the numbers. When the room is complete it shows `room.complete` instead, and when only plus items are left, `room.paused`.
- **SCREEN-26** If it is my turn to choose the next item, a button `room.choose` opens the list of missing items. Items that need plus show `room.needs_plus`, and the tea glass without a shelf shows `room.needs_shelf`.
- **SCREEN-27** The recap shows the shared number and the lines, each with `recap.thank` unless it is my own line. Before the first recap it shows `recap.none`. Without lines it shows only the number, or `recap.done_zero` when that is 0.
- **SCREEN-28** While the news shown is `item_arrived`, the cat in the message is the celebrating one.

## Chores and settings

- **SCREEN-29** The chore list shows name, answer to who does it and how often. Changes that need my answer come first with the pill `chores.your_opinion`. Other open changes show `chores.waiting`, and accepted ones `chores.starts`. The chore itself stays in the list as it is now. The main button is `chores.add`. While a change needs me, the tab has a dot, which screen readers hear as `tabs.needs_you`.
- **SCREEN-30** The chore panel has the name, the icon, the question «کی انجامش بده؟» with its four answers, the days, and my own rating for `turn` and `split`. Screen readers hear an icon as its chore's ready-made name (CHORE-4), and `other` as `chore.icon_other`. `own` chores also show `chore.for_everyone`. Before saving a change that needs everyone, it says so with `chore.needs_all`.
- **SCREEN-31** The change panel says who suggested what and when it would start, who has agreed so far, and asks for my rating when needed. Buttons: `change.yes` and `change.no`. For the person who suggested it: `change.withdraw`. Someone who might be removed sees `change.remove_me` and no buttons.
- **SCREEN-32** Settings: house, cat and own name, invite link, opening on another device, make-up cards, plan, the balance line, removing a member and leaving. Removing is shown from three active members on, and the invite link and the other device not in a sample house. Leaving and removing ask once more before they happen.
- **SCREEN-33** The plan panel shows the current state and last day, what is included, the two prices and `plan.buy`. After buying it says `plan.free_for_now`.

## Moving in, and the sample house

- **SCREEN-34** A move-in draft appears to active members like a change that needs them. It opens the agree screen with `agree.move_in` as its title, and the arriving member sees `agree.move_in_me`.
- **SCREEN-35** The demo bar sits outside the app: the three people, next day, next week and start over. It looks clearly different from the app. `demo.leave` opens the create screen.

## Where the drawings differ

The drawings came first. In these points the rules win: the drawn recap shows who said thanks, which nobody else may see (GAME-8); numbers are written as digits; chores follow chore order; and the drawn week leaves out some turns.
