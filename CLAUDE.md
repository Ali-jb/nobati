# Nobati (نوبتی)

A Persian web app that helps people who live together agree on who does which chore. This version is a demo.

**Status:** product spec, brand book and design system are agreed. The technical spec is not written yet. Do not write app code until the founder has approved it.

## Read before you work

| When you are | Read |
|---|---|
| Starting any task | `docs/product-spec.md`: what the app does. Its principles settle anything unclear. |
| Building or changing a screen | `docs/design/design-system.md`, then look at the matching page in `docs/design/screens/` and at `docs/design/styles/components.png` |
| Writing any text a user will see | `docs/design/brand-book.md`, sections "Voice" and "The cat" |
| Building the chore split | `docs/product-spec.md`, sections 4 and 5, and `docs/research/split-simulation.js`, which tests those rules |
| Questioning a past choice | `docs/decisions.md` |

If two documents disagree, the product spec wins on behaviour, the design system on looks and the brand book on words. Tell the founder about the conflict.

## Rules that are easy to break

- Use the tokens in `docs/design/styles/tokens.css`. No raw colours, sizes or new fonts in components.
- Start from the matching page in `docs/design/screens/`, or from an example in `docs/design/styles/components.html`. Their styles are in `docs/design/styles/components.css`. Build something new only if nothing there fits.
- The pages in `docs/design/screens/` are drawings with example data, not app code.
- One brick button per screen or panel.
- No red for problems, no rankings, no scores per person, no counts of missed chores. A chore that is still open never shows a name to the house.
- Never link a chore to women or men, including in example data.
- Persian, right to left, Persian digits, Jalali dates, weeks from Saturday. Spoken, friendly tone («تو», not «شما»).
- Light theme only. Three tabs only. No weekly grid.
- Payment, SMS and login codes are pretend. Load nothing from outside servers at runtime, including fonts and icons.

## Before you call a screen finished

1. Look at it in a browser at 390 and 360 px wide, and compare it with its drawing in `docs/design/screens/`.
2. Check its empty, loading, no-connection and error states.
3. Use it with the keyboard only, and with text at 200%.
4. Read every Persian sentence against the brand book's "We never say" column.

## Working with the founder

- They know Scala and Python but not front-end, so explain front-end choices in plain words.
- Keep every project document in `docs/`. When a decision changes, update `docs/decisions.md` and the document it affects.
- After changing a design document, style or screen, run `python3 docs/design/build_pdf.py` to refresh the pictures and PDFs.
