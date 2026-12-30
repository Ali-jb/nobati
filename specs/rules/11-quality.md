# Quality

- **QUAL-1** Commands and views answer within 300 ms for 95 of 100 requests on a normal laptop, with 50 houses being used at the same time. The split may take longer (SPLIT-11).
- **QUAL-2** When one member changes something, the others who have the app open see it within 10 seconds without doing anything.
- **QUAL-3** The first visit downloads at most 500 KB, fonts included. A later visit shows the last known screen within one second.
- **QUAL-4** Without a connection, the last known view stays on screen with the line `common.offline`. Buttons that send something are disabled. When the connection returns, the view refreshes by itself.
- **QUAL-5** The app loads nothing from other servers while running: no fonts, icons, scripts, statistics or maps.
- **QUAL-6** The app can be installed on a phone's home screen, with the name and icon from the brand book, and opens there without browser bars.
- **QUAL-7** The device secret (HOUSE-2) and invite codes come from a secure random source. The secret has at least 128 bits, is not readable by scripts in the page, and never appears in a URL, a log or a view. Invite codes have at least 10 characters.
- **QUAL-8** After 10 wrong invite or move codes from one address within 10 minutes, further tries give `slow_down` for 10 minutes, also with a right code. Tries during that time do not make it longer. Behind the project's own proxy, the address is the one the proxy reports.
- **QUAL-9** Logs contain no names, chore texts, guesses, ratings or secrets.
- **QUAL-10** Text typed by people is always shown as plain text, never as markup.
- **QUAL-11** All data survives a restart of the app and of the computer.
- **QUAL-12** One command starts the whole app from a fresh copy of the project, on any computer with Docker. No other setup is needed. **(judged: try it in an empty folder)**
- **QUAL-13** The app reports its health at one address, and says it is healthy only when it can reach its database.
- **QUAL-14** Every screen meets WCAG 2.2 level AA: contrast, keyboard use, visible focus, names for screen readers, targets of at least 44 px, and text at 200%. An automatic check runs on every screen. **(judged: once per release, use the main flow with the keyboard only and with a screen reader)**
- **QUAL-15** Screens match the drawings in `docs/design/screens/` in layout, colours and text. **(judged: compare side by side when a screen is first built or its drawing changes)**
- **QUAL-16** The controls for tests (`testClock`) exist only when the app is started in test mode. Otherwise they give `not_found`.
