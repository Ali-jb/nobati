# Decision log

Last updated 2026-12-30. The full product rules are in [product-spec.md](product-spec.md).
Most sources were read as search summaries, so treat the numbers as directional.

| Topic | Decision | Why |
|---|---|---|
| Users | Adults of about 18 to 35 living together inside Iran; no children yet | Founder's choice |
| This version | A demo. Payment, SMS and login codes are pretend | Limited time |
| Core idea | The app proposes a split; people adjust and accept it | Algorithmic splits are [not always seen as fair](https://minlee.ischool.utexas.edu/materials/Publication/2017-CSCW-AlgorithmicMediation_Fairness.pdf); [control over the outcome helps](https://minlee.ischool.utexas.edu/materials/Publication/2019-CSCW-Al_ProceduralFairness.pdf) |
| Reminders | They come from the app, never from a housemate | Chore apps often [add work for the person already overloaded](https://www.technologyreview.com/2022/05/10/1051954/chore-apps/) |
| Opening hook | Add up everyone's guess of their own share | In one study, [27 of 37 couples overclaimed](https://anderson-review.ucla.edu/overclaiming-credit/) |
| Chore behaviour | Four types, shown to users as the question «کی انجامش بده؟» | Any chore can use any behaviour, and new ones can be added |
| Ironing | Suggested as "Each their own", with "I'll do everyone's this time" | Never assigned by gender |
| Game | The house plays as one team; no rankings or blame | Apps mostly [reward individuals, not the family](https://dl.ifip.org/hal-01758462v1); [appreciation softens unequal work](https://news.umich.edu/u-m-study-dont-take-your-cohabitating-partner-for-granted) |
| Homes of two | The guess screen says the total is shared, and does not promise a private guess | With two people, each can work out the other's guess from the total |
| Balance | Each person sees only their own | Avoids turning it into a ranking |
| Revenue | 30 days with everything, then one payment per house; fair splitting stays free | A paywall at the start would block housemates from joining. [Hard paywalls do convert better](https://www.revenuecat.com/state-of-subscription-apps-2026/) (10.7% against 2.1%), so revisit this before launch. |
| How we build | Specs first, tests as data, disposable code. The [specs](../specs/README.md) define all behaviour, and the code can be rebuilt from them | Founder's choice. Projects with separate tests per language saw them [drift apart](https://arxiv.org/abs/2608.04115). |
| Test-first | A whole area's scenarios first, then its code | Founder's choice, done in batches, because one-by-one cycles used [3 to 8.5 times the tokens](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html) in a small experiment |
| Architecture | [Modular monolith](engineering/architecture.md) in one Docker image | Founder's suggestion. Easy to deploy, and one module can be rebuilt alone. |
| Devices | Real phones join by link, and a sample house works on one device | Founder's choice |
| Moving in or out | New split from the next week; removal needs everyone else | Founder's choice |
| Models | Smaller models do most of the building; Opus only for [critical parts](engineering/plan.md#who-does-what) and the main session | Founder's choice, to lower token cost |
| Hosting | [Hamravesh Darkube](engineering/deployment.md), as a Docker image, on the free address https://nobati.darkube.ir | Founder's choice, instead of running it on their own computer. Addresses under `darkube.app` are filtered inside Iran. The free address comes with https, which a plain IP does not, and installing the app needs it. |
| Merging | The agent moves finished work to main when all checks pass | Founder's choice |
| Backend | Python with FastAPI | The founder knows Python and can review the important logic |
| Database | MongoDB | The founder knows it, and a house fits one document. Revisit when real billing arrives. |
| Front end | React with TypeScript, as an installable web app | Suits a polished, app-like experience, with [right-to-left and Persian calendar support](https://react-spectrum.adobe.com/react-aria/internationalization.html) |
| Visual direction | Palette, "This week" screen and house-and-cat logo from the «خونه‌مون» option, with the full date («دوشنبه ۷ دی») at the top left | Founder's choice from three options |
| Brand and design | [Brand book](design/brand-book.md) ([PDF](design/brand-book.pdf)) and [design system](design/design-system.md) ([PDF](design/design-system.pdf)) | Small design questions are already answered, so later work does not stop for them |
| Screens | Seven [screens](design/design-system.md#screens) drawn before the technical spec | Judge the feel before any code, and leave less for the dev agent to guess |
| The cat | One cat per house, named by its people during setup, with «کوکو» as the suggested name. It gives the reminders | A reminder from a cat never feels like a housemate nagging |
| Tagline | «کارهای خونه، بی‌دعوا» | Founder approved |
| Unfinished chores | Warm yellow instead of red, and no name shown to the house | Red and names feel like blame |
| Date | Full date at the top left, no weekly grid | The grid looked too complicated |
| Theme | Light only for the demo | Limited time |
| Rattle and Blood | Not used | Weeks old; [Rattle](https://www.it-connect.tech/rattle-anthropic-unveils-a-rust-inspired-language-but-what-is-it-for/) is a research preview and [Blood](https://www.it-connect.tech/opencode-creators-launch-blood-a-programming-language-for-the-ai-agent-era/) is pre-alpha |

## Before a real launch
- Host inside Iran and avoid foreign services at runtime, because of the [2026 blackout](https://en.wikipedia.org/wiki/2026_Internet_blackout_in_Iran).
- Choose how reminders reach people. iPhone web notifications need [the app on the home screen](https://documentation.onesignal.com/docs/en/web-push-for-ios).
- Interview real households and check Persian app stores for competitors.
- Check name, domain and trademark availability.

## Name
- «نوبتی» (Nobati) is the working name for the demo. An existing [appointment-booking app](https://nobati.app/) uses it, so choose again before any public launch.
- Rejected: «نوبت کیه؟» (too sharp and blaming) and «نوبت‌خونه» (founder didn't like it).
- «خونه‌مون» is used by at least [a property site](https://www.elitedesign.ir/portfolio/khoonamoon/) and [a web app](https://khunamoon.zharfabeen.com/).
