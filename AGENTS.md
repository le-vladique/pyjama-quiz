# Rules for AI agents

A party quiz: Python standard library server, two plain HTML pages, no build step and no dependencies beyond `vendor/segno`. Keep it that way.

- `questions.py`: names, PIN and questions. For a new quiz, edit only this and `files/`.
- `server.py`: state, scoring, API. Stages: lobby, q (question), a (answers open), r (reveal), s (scoreboard), end. `check()` validates `questions.py` at start.
- `tv.html`: the big screen, animations and the music (made live with Web Audio). `player.html`: guests' phones and the host remote.
- `autopilot.py`: presses Next for the host.
- `data/`: the live game. Never delete or edit it during a party.

Helping someone make a quiz:
- Ask who is coming, who hosts, and what photos, sounds and stories they have. Every person should be the answer about once.
- Keep options short (under 30 characters), four per question, and spread the correct position.
- A file name must not give the answer away on screen, and personal photos stay out of any public repository.
- Shrink photos to about 1600 px wide and convert HEIC and MOV. For `zoom`, use a tight crop as `media` and the full photo as `reveal`. Do not alter people's faces or bodies.
- Set `clip` for each sound or video, and `rsecs` for a reveal sound or video.

Before you finish: `python3 test/test_quiz.py` (a second), and after a change to a page `node test/browser.js` (about a minute and a half, needs `playwright-core` and Chrome), then look at `test/shots/`.
