# Nobati design system

The rules and values for building نوبتی screens. For voice, logo and the cat, see [brand-book.md](brand-book.md). Values, component styles and examples live in `styles/`, and full screens in `screens/`.

## Principles

1. **One main action per screen.** One brick button. Everything else is quieter.
2. **Show it when it is needed.** Extra options open in a panel. They do not wait on the screen.
3. **Say it with words.** Colour and icons support a word, never replace it.
4. **Never blame.** No red, no miss counts, no names beside a problem.

## Colour

| Token | Value | Use it for |
|---|---|---|
| `--mist` | `#e6f4f1` | Screen background, soft buttons, icon circles |
| `--surface` | `#ffffff` | Cards, rows, fields, panels |
| `--ink` | `#0c3331` | Main text |
| `--muted` | `#3c6260` | Secondary text, inactive tabs |
| `--teal` | `#14716c` | Room walls, "done", selected choices, text links |
| `--brick` | `#b8472f` | The main button |
| `--brick-dark` | `#8f3322` | Main button while pressed, floor edge |
| `--brick-text` | `#a13a24` | Active tab |
| `--peach` | `#ffb59c` | Thanks button, a housemate colour |
| `--glow` | `#ffd9a0` | "Still open", make-up cards, lamplight |
| `--night` | `#16324f` | Window sky, a housemate colour |
| `--leaf` | `#5fae5b` | Plants, a housemate colour |
| `--line` | `#cfe5e1` | Dividers, empty progress bar, disabled buttons |
| `--field-border` | `#6f918d` | Borders of fields and rating circles |

**Safe text pairs.** Normal text needs at least 4.5 to 1.

| Text on ground | Contrast | Text on ground | Contrast |
|---|---|---|---|
| Ink on surface | 13.7 | White on teal | 5.8 |
| Ink on mist | 12.1 | White on brick | 5.3 |
| Ink on glow | 10.2 | White on night | 13.1 |
| Ink on peach | 8.1 | Teal on surface | 5.8 |
| Ink on leaf | 5.0 | Teal on mist | 5.2 |
| Muted on surface | 6.8 | Brick text on mist | 5.9 |
| Muted on mist | 6.0 | Brick text on surface | 6.7 |

Do not put glow or peach text on teal, ink on teal, or brick on teal.

**Housemate colours**, in joining order: teal, night, peach, glow, leaf. The first two carry white letters and the others carry ink. Always show the name too.

## Type

| Token | Font | Size / line | Weight | Use |
|---|---|---|---|---|
| `--text-number` | Baloo Bhaijaan 2 | 76 / 88 | 800 | The «۱۴۰٪» moment |
| `--text-display` | Baloo Bhaijaan 2 | 40 / 56 | 800 | Today's chore |
| `--text-title` | Baloo Bhaijaan 2 | 28 / 40 | 800 | Screen titles |
| `--text-heading` | Baloo Bhaijaan 2 | 20 / 30 | 800 | Sections, questions |
| `--text-button` | Vazirmatn | 17 / 26 | 700 | Buttons |
| `--text-body` | Vazirmatn | 16 / 26 | 400, 700 | Everything else |
| `--text-small` | Vazirmatn | 14 / 22 | 400, 700 | Details, status |
| `--text-tab` | Vazirmatn | 13 / 18 | 500, 700 | Tab bar only; the smallest size allowed |

Use a token as a whole, such as `font: var(--text-body)`, then set the weight if it needs 700.

Persian needs tall lines. Do not tighten them, and never add letter spacing, because it breaks the joined letters.

## Space, shape and movement

- **Spacing:** 4, 8, 12, 16, 20, 24, 32, 48 px (`--space-1` to `--space-12`). Screen sides 20, inside cards 20, between cards 12, between sections 24.
- **Corners:** fields 16 (`--radius-field`), cards and panels 28 (`--radius-card`), buttons and status pills fully round (`--radius-pill`).
- **Depth:** no shadows. White on mist is enough. Behind a panel, use `--scrim`.
- **Movement:** taps 120 ms, panels 240 ms, a new room item 600 ms, all easing out. Only the new-item moment is playful. When the phone asks for reduced motion, everything appears at once.

## Layout

- Design at 390 px wide and check at 360. On larger screens, keep the app in a centred column up to 480 px wide on mist.
- **Top:** a title on the right. "This week" shows the wordmark and the full date, such as «دوشنبه ۷ دی». "Our house" shows the house's own name. "Chores" shows its title and the settings button.
- **Middle:** the most important card first.
- **Bottom:** the main button stays in reach above the edge. On the three main screens, the tabs sit below it, always the same: «این هفته», «خونه‌ی ما», «کارها».
- **During setup** there are no tabs. A back button and five progress steps replace them.

## Screens

Each picture is a real page in `screens/`, built only from `styles/components.css`. Open one in a browser to see it at any width.

**Setup** (guess, total, rate, agree)

![Setup screens](screens/setup.png)

| Screen | What matters | Other states |
|---|---|---|
| **Guess** `1-guess.html` (F5) | The house lights up as the slider moves, in steps of 5. The privacy line stays under the title. In a house of two it reads «جمع حدس‌هاتون رو با هم می‌بینین», because each person can work out the other's guess. | After sending, it goes straight on to rating, so nobody waits twice. The total appears as soon as everyone has guessed. |
| **Total** `2-total.html` (F5) | One lit house for each 100%. Shows the total only, never who guessed what. | 100% or less: «انگار یه‌کم کار هست که هنوز کسی ندیده. با هم پیداش می‌کنیم.» |
| **Rate** `3-rate.html` (F6) | One chore at a time. Nothing is selected at first, and the button waits for an answer. Tapping an icon goes back to that chore. | Last chore: the button says «تموم شد». Then the sleeping cat waits: «بقیه که تموم کنن، پیشنهادم رو نشون می‌دم.» |
| **Agree** `4-agree.html` (F7 to F9) | Only chores the app splits have names. Shows who has accepted, never who has not. «عوض کنیم» opens a panel for swapping two chores. | After a swap, earlier acceptances clear: «تقسیم عوض شد. یه نگاه دیگه بندازین.» |

«چرا این‌جوری تقسیم شد؟» opens a panel: «امتیازهای همه رو کنار هم گذاشتم و کاری کردم که به هیچ‌کس زیاد سخت نگذره.» It never shows anyone's ratings.

**The three tabs**

![The three tabs](screens/tabs.png)

| Screen | What matters | Other states |
|---|---|---|
| **This week** `5-this-week.html` (F10 to F12) | Today's turn, then the rest of the week in day order. Rows are plain: chore on the right, person and day on the left. | Nothing today: the sleeping cat replaces the card. Open or done chores get a status pill. |
| **Our house** `6-our-house.html` (G1 to G6) | A dashed outline shows where the next item will go. One kind line for each person, in joining order. No thanks button on your own row. | Bar full: the celebrating cat and the new item. If someone did nothing that week, show only the house result and no personal lines, so nobody stands out. |
| **Chores** `7-chores.html` (F14 to F18) | Tapping a row edits it in a panel. A change that needs everyone's agreement appears first, with «نظرت چیه؟». | The change panel says who suggested it and that it starts next week, with «قبوله» as the main button |

## Components

![Component examples](styles/components.png)

| Component | Use it for | Rules |
|---|---|---|
| **Top bar** | The top of "This week" | Wordmark on the right, full date on the left, on top of the room picture. |
| **Progress steps** | Setup only | Back button on the right. Five steps, filling from the right. |
| **House gauge** | A share of the housework | Fills with light from the floor up. Always with the number beside it. |
| **Slider** | The guess | Fills from the right. Words at both ends. |
| **Tab bar** | Moving between the three tabs | Icon and word. The current tab uses `--brick-text` and bold. |
| **Main button** | The one main action | One per screen or panel. 52 px high. Says what it does. |
| **Soft button** | The honest alternative, such as «امروز نمی‌تونم» | Same size as the main button. Never make it look shameful or hidden. |
| **Warm button** | «دمت گرم» only | Peach with a heart. Stays pressed after sending. |
| **Quiet button** | Undo and small links | Teal text, no fill. At least 44 px high. |
| **Today's card** | Your turn today | Chore name in `--text-display`. If you have several, show one and list the rest below. |
| **Chore row** | The chore list | Icon, name, person and day, status. The whole row opens details. When a chore is still open, leave the person's name out. |
| **Status pill** | «این هفته», «انجام شد», «هنوز بازه» | Teal means done, lamplight means still open. Always with words. |
| **Proposed split** | Agreeing on chores | Everyone in joining order, never by amount of work. Each chore is a pill with its icon. |
| **Avatar** | A housemate | First letter on their colour. |
| **Choice list** | «کی انجامش بده؟» and similar | Up to four choices, with a sensible one already selected. |
| **Text field** | Names | Label above, always visible. Offer suggestions as pills. |
| **Rating** | How much you mind a chore | 1 on the right, 5 on the left, words at both ends, and the line «فقط خودت این رو می‌بینی» under the screen title. |
| **Cat message** | Reminders and empty screens | One cat per screen. Two short sentences at most. |
| **Room progress** | The shared game | House total only. The bar fills from the right and never goes down. |
| **Make-up cards** | After a missed chore | Face down until tapped. Only the person whose turn it was sees them. |
| **Panel** | Trading, details, thanks | Slides up from the bottom, with a title and a close button. One at a time. |

## Building the shared room

A new house starts with `room-empty.svg`. Each unlocked item is drawn on top, on the same 390 × 384 grid. `room.svg` is only a finished example, so do not use it in the app.

Draw in this order: empty room, rug, the other items, then `cat-sit.svg` again at 150, 234 (130 × 112), so the cat sits on the rug. The `.scene` classes in `styles/components.css` already hold these positions, and `screens/6-our-house.html` shows them in use.

| File | x, y | Width × height |
|---|---|---|
| `item-rug.svg` | 50, 316 | 292 × 56 |
| `item-shelf.svg` | 200, 112 | 160 × 52 |
| `item-tea.svg` (needs the shelf) | 328, 122 | 30 × 28 |
| `item-frame.svg` | 204, 166 | 88 × 70 |
| `item-lamp.svg` | 300, 176 | 80 × 168 |
| `item-plant.svg` | 14, 230 | 76 × 112 |
| `item-samovar.svg` | 90, 252 | 60 × 87 |

## States every screen needs

| State | What to show |
|---|---|
| Empty | The sleeping cat, one friendly sentence and, if useful, one button |
| Loading | The layout in `--line` shapes. No spinner before one second. |
| No connection | Keep the last known week on screen, with a calm line at the top |
| Form problem | Under the field, in ink with an icon: say how to fix it, such as «برای خونه یه اسم بذار» |
| Done | The pill turns teal, with an undo button for a few seconds |
| Waiting for others | Who has accepted so far. Never "who we are waiting for". |

## Persian and right to left

- Set `lang="fa" dir="rtl"` on the page and use logical CSS (`margin-inline-start`, not `margin-left`).
- Flip arrows that mean forward or back. Do not flip the check mark, the logo or the room.
- Persian digits everywhere: «۱۲ کار از ۱۶», «۱۴۰٪», «۹۹٬۰۰۰ تومان».
- The percent sign goes on the left of the number. A number standing alone needs the invisible character `U+061C` before it, or the sign jumps to the right. See `screens/2-total.html`.
- Jalali dates, with weeks starting on Saturday.
- Use the half-space: «می‌شه», «خونه‌ی ما», «ظرف‌ها».
- Allow room for long names, and wrap instead of cutting them off.

## Accessibility

- Touch targets are at least 44 px.
- Every control works by keyboard and shows the focus ring (`--focus`).
- Use real buttons, inputs and headings, so screen readers can follow.
- Text can grow to 200% without anything overlapping.
- Decorative pictures have empty descriptions. The room describes its items.

## Adding something new

1. Can an existing component do it? Use that.
2. If not, build it from the tokens. A new colour or size needs a reason written here.
3. Check it against the four principles and the "never" list in the brand book.
4. Add its styles to `styles/components.css`, an example to `styles/components.html`, and its rules to the table above.
5. Run `python3 build_pdf.py` to refresh the images and PDFs.

## Files

| File | What it holds |
|---|---|
| `styles/tokens.css` | Colours, text styles, fonts, spacing, corners and timing |
| `styles/components.css` | Component, room and screen styles |
| `styles/components.html` | One example of each component |
| `screens/` | Seven full screens and their pictures |
| `assets/` | Logos, illustrations, interface icons, chore icons and both fonts |
| `build_pdf.py` | Rebuilds the pictures and PDFs |

The app is light only for now. Because components use token names and not raw colours, a dark theme can be added later in `styles/tokens.css`. The vacuuming icon is a stand-in, since the icon set has no vacuum cleaner.
