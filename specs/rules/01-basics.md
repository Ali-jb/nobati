# Basics

Rules that every other file relies on.

## Words

| Word | Meaning |
|---|---|
| **House** | The group that shares chores. Holds everything else. |
| **Member** | A person in the house. **Active** members get chores. An **arriving** member has joined a house that is already running and waits for the others to agree. |
| **Joining order** | The order in which members joined. Used wherever a list of people needs an order. |
| **Chore** | Something the house does repeatedly |
| **Turn** | One chore on one day. Its **owner** is the person whose turn it is. |
| **Setup** | The time before the first split is accepted. After it, the house is **living**. |
| **View** | Everything one member can see, as defined in `api.yaml` |
| **News** | A private message to one member, delivered by the cat |

## Time

- **BASE-1** All times are Tehran time (UTC+03:30 the whole year). A house day starts at 04:00 and ends just before 04:00 the next morning, so dishes washed at 01:00 count for the evening before. "Today" always means the house day.
- **BASE-2** A week starts on Saturday at 04:00 and ends just before the next Saturday at 04:00.
- **BASE-3** The result depends only on the commands and the time. If nobody opens the app for days, the house looks exactly as if every day change had happened at its own moment.

## Commands

- **BASE-4** A command either succeeds completely or changes nothing. A failed command returns one error code from `api.yaml`.
- **BASE-5** Commands for the same house happen one after another. When two people act at the same moment, both actions count, or the second one gets an error because of the first. Nothing is silently lost.
- **BASE-6** Repeating a command that already took effect succeeds and changes nothing. This holds for `everyoneIsHere`, `finishChores`, `acceptSplit`, `answerChange` with the same answer, `markDone`, `cantToday`, `takeTurn` by the same person, `sendThanks` and `seenNews`, for as long as the effect still stands.
- **BASE-7** Checks happen in this order: is the caller known (`not_member`), is the input valid (`bad_input`), does the thing exist (`not_found`), may this person do it (`not_yours`), and last whether it is possible now. `slow_down` and `not_in_demo` come right after the first check. `house_full` comes before `busy`. `needs_plus` comes after everything else, so the app never offers to sell something that would not work.

## Text

- **BASE-8** Names and other typed text are cleaned before use: spaces at the ends are removed, repeated spaces become one, and Arabic ي and ك become Persian ی and ک. Length is counted after cleaning. Empty or too long text gives `bad_input`.

| Text | Length |
|---|---|
| House name | 1 to 30 |
| Cat name | 1 to 20 |
| Member name | 1 to 20 |
| Chore name | 1 to 24 |
| Make-up card | 1 to 40 |

- **BASE-9** The API uses plain digits, dates like `2026-12-28` and times like `2026-12-28T19:00`. Screens show Persian digits, Jalali dates and the texts from `copy.fa.yaml`.

## Privacy

- **BASE-10** A view contains only what its owner may see:

| Information | Me | Housemates |
|---|---|---|
| My ratings, my guess, my news, my reminder | Yes | Never, in any form |
| That an unfinished turn from an earlier day is mine | Yes | Never. They see the chore and the day, without a person. |
| That I drew a make-up card, and which one | Yes | Never. A finished card only makes the open turn disappear earlier (WEEK-20). |
| My running total | Yes, except when it would give away someone else's (SPLIT-12) | Only whether the house as a whole is balanced |
| Planned, today's and done turns, with names and times | Yes | Yes |

- **BASE-11** Nobody can read or change a house they are not a member of. The only exception is the short invite preview (HOUSE-6).
