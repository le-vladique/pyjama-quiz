# Pyjama Quiz

A party quiz for your living room, in the spirit of Jackbox and Kahoot. The TV shows the questions, everyone answers on their phone, and the questions are about your own friends: their fridges, childhood photos, snoring.

![The TV and a phone during the sample quiz](docs/screens.jpg)

- Up to 10 players plus a host. Guests scan a code on the TV and take a selfie; there is no app or account.
- Pictures (with a slow zoom-out), sounds and videos, for the question and for the answer.
- Music that builds up with the timer, scoreboards and a final podium.
- Runs on your computer over home Wi-Fi. Nothing goes to the internet.

## Try it

You need [Python](https://www.python.org/downloads/) 3.9 or newer. There is nothing else to install.

1. Download this repository (green **Code** button, **Download ZIP**) and unpack it.
2. Mac: double-click `Start Quiz.command`. If macOS refuses to open it, run `python3 server.py` in Terminal from this folder. Windows: double-click `Start Quiz.bat`.
3. Allow network access if the computer asks: the phones need it.
4. Open the **TV** address it prints in Chrome or Edge on the computer connected to the TV, and click once to start the sound and full screen.
5. Scan the code with your phone. The host taps their name and types the PIN (`1234` in the sample).

## Make it yours

Edit `questions.py`: names, PIN and questions, with every option explained at the top of the file. Put pictures, sounds and videos into `files/`. Restart the server after a change; if something is wrong, it tells you which question to fix.

File types: jpg, png, webp, gif, mp3, m4a, wav, mp4, webm. iPhone HEIC photos and MOV videos need converting first.

You can also open this folder in Claude Code or a similar tool and say what you want: `AGENTS.md` tells it how the quiz works.

Questions that work well: whose fridge, whose childhood photo, a very tight crop of something ordinary, who is snoring, whose voice is this, and which answer was written by AI. About 15 questions take half an hour.

## Party night

- Do a test run with two phones the day before, then tap **Remove all players** on the host's phone.
- Computer, TV and phones must be on the same Wi-Fi, not a guest network. The computer must stay awake.
- The lobby is silent until the first guest joins. That is on purpose.
- The host's phone is the remote. On the TV computer, the right arrow or space also moves on, **R** repeats a clip and **M** mutes the music.
- Prefer not to press Next? When everyone has joined, run `python3 autopilot.py 12` in a second window: it runs the show and leaves 12 seconds to talk after each answer. To pause, create an empty file `data/PAUSE`; delete it to continue.

## If something goes wrong

| Problem | Fix |
|---|---|
| Phone warns that the page is not secure | Tap Continue. It is plain http on your own Wi-Fi. |
| Phone cannot open the page | Same Wi-Fi? Firewall allowed? VPN off? |
| Someone picked the wrong name | Before the game, tap **Remove all players** and let everyone join again. |
| Picture lags | Connect the computer to the TV with a cable instead of streaming the screen. |
| Port 8080 is taken | Mac: `QUIZ_PORT=8090 python3 server.py` |

Scores, joined phones and selfies are kept in `data/`, so a restart does not lose the game. Delete that folder to erase them. The PIN only keeps out jokers: do not put this on the open internet.

MIT licence: use it, change it, share it. QR codes by [Segno](https://github.com/heuer/segno) (BSD licence, included in `vendor/segno`).
