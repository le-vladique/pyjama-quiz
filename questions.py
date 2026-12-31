"""Your quiz. This is the only file you need to edit. Pictures, sounds and videos go into files/."""

TITLE = "Pyjama Quiz"
HOST = "Alex"            # runs the game from their phone and does not play
PIN = "1234"             # the host types this once on their phone. Change it!
PLAYERS = ["Sam", "Kim", "Robin", "Charlie", "Jo"]   # 1 to 10 names, letters, digits, spaces and hyphens
SCOREBOARD_AFTER = [3]   # show the scores after these question numbers (the final podium is automatic)
TAGLINES = ["Phones ready. Snacks closer.", "No looking in other people's fridges.", "Socks are optional. Pyjamas are not.", "Somebody here snores. We have proof."]
EXTRA_FACES = {}         # friends who are not playing but appear in "authors": {"Pat": "pat.jpg"}

# Each question:
#   emoji, title   the splash card before the question
#   text           the question itself
#   secs           time to answer
#   options        2 to 5 of (label, [players whose selfies to show next to it])
#   right          the correct option, counting from 0
#   note           the line shown with the answer
# Optional:
#   media          picture, sound or video shown with the question
#   reveal         picture, sound or video shown with the answer
#   zoom           True: the picture starts zoomed in and slowly pulls back
#   parts          labels while a sound plays: [(second it starts, label), ...]
#   clip           length of the sound or video in seconds (autopilot waits for it)
#   rsecs          length of a reveal sound or video, so phones do not spoil it. 10 seconds at most
#   authors        who wrote each option, shown with the answer: player names or an emoji
QUESTIONS = [
 dict(emoji="🔎", title="MYSTERY OBJECT", text="What are we looking at?", secs=20, right=1,
      media="sample-object-question.png", reveal="sample-object.png", zoom=True, note="A cactus! Please do not hug it.",
      options=[("A cucumber", []), ("A cactus", []), ("A crocodile", []), ("A pickle", [])]),
 dict(emoji="🙀", title="WHO IS THAT?", text="First an alarm clock, then something else. What is it?", secs=20, right=3,
      media="sample-sound.mp3", parts=[(0, "Alarm"), (2.6, "???")], clip=6, note="A cricket. It will be there all night.",
      options=[("A smoke alarm", []), ("A squeaky bed", []), ("A tiny robot", []), ("A cricket", [])]),
 dict(emoji="🐨", title="SLEEPYHEAD", text="How long can a koala sleep in one day?", secs=20, right=2, note="Up to 22 hours. Respect.",
      options=[("8 hours", []), ("14 hours", []), ("22 hours", []), ("All 24", [])]),
 dict(emoji="🕵️", title="WHO DID THIS?", text="Who is running this quiz tonight?", secs=15, right=0, note="Alex! Complaints go there.",
      options=[("Alex", ["Alex"]), ("Sam", ["Sam"]), ("Kim & Robin", ["Kim", "Robin"]), ("Jo", ["Jo"])]),
 dict(emoji="🧠", title="HUMAN OR MACHINE?", text="Why were you late? Which excuse did AI write?", secs=30, right=1, authors=["Sam", "🤖", "Kim"],
      note="The duck was AI!", options=[("My sofa would not let me go.", []), ("A duck asked me for directions and we got talking.", []), ("I was on time, you were all early.", [])]),
]
