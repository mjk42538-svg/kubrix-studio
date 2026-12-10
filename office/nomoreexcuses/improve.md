**6 Dec 2026 (user order): new style office/style_refs/stickman_night.md + alternate GRAPHIC/REFLECTION. The ladder still applies inside it; #8 series payoff DONE 10 Dec (obsession Part 2). Next: #9 below.**

# Improvement plan: make each video better than the last (user request, 29 Nov 2026)

**1 Dec 2026 (user order): new house style = office/style_refs/kinetic_red.md. Ladder below still applies inside the new style
(the HUD/counter idea becomes a big on-screen number like the 06:00 alarm or 1-2-3 countdown; dialogue = the coach yelling).
First kinetic-red video: focus = "match the reference style" (palette, word-by-word type, icon per line, cut rate, censored swears).**
Rule (every run): pick ONE aspect below, push it as far as you can in today's video, and keep everything that already works.
- Default: take the first aspect in the ladder whose Status isn't DONE. If yesterday's stats show a clear weakness
  (low average % viewed, a drop in the first 3 s, no comments), fix that aspect first.
- Write "Improvement focus: <aspect>, what changed, how to judge it" in the episode brief.md, and update the ladder Status below.
- The next run checks that video's retention/comments against the previous ones and adds a line to lessons.md (kept / reverted / tune).
- Never lose an earlier gain: once an aspect is DONE it stays in every video.

## What the user's reference videos do (sheets in references/)
Ref 1, "WHO SURVIVES?" (@lk.animator, 40 s, music-driven, very loud mix). Personified emotions (PROCRASTINATION, FEAR, ADRENALINE,
OBSESSION, RAGE) are little stickmen with FACES, each trapped in an engine cylinder. A live HUD stays on screen the whole time
(RPM / FUEL % / SLOW MOTION) and changes every second. Each character has a name tag plus a one-line dialogue box ("NO, NO, NO!",
"THAT WON'T STOP ME.", "I'LL RIP YOU APART!"). Elimination format: losers get crushed ("ELIMINATED"). Fuel runs down to 14 %, RPM to 0,
and the winner (Obsession) says "WORTH IT." The hook is a question the viewer wants to predict = comments.
Ref 2, "¿QUÉ LE GANA AL TALENTO?" (@hierro_project, 45 s). Illustrated stickman (face, eyebrows, sweat, limbs) lifting a barbell on a
night city rooftop with string lights. A big DÍA 1 → 7 → 30 → 47 → 127 → 210 → 313 → 365 counter and a weight tag
(40 KG → 220 KG) climb all video. Labeled rivals (EGO, TALENTO, MOTIVACIÓN) laugh ("JA JA"). Low point: rain, lightning, gray frame,
doubt labels ("NO ES PARA TI", "EL TALENTO NO SE ENTRENA"). Turning line: "NADIE VA A VENIR A SALVARTE." Light changes with time
(night → sunset → day). The hero's name is revealed letter by letter (DISC___ → DISCIPLINA, golden glow ring), then "El talento se cansa.
La disciplina, no." It ends on a cliffhanger question: "Ahora viene alguien más fuerte. ¿Quién crees que es?" (series + comments).
What both share: characters with emotions acting out a story (not an infographic), one continuous world instead of slide cuts,
a number on screen that always moves (built-in progress = people stay to see the end), personified concepts with labels,
a question hook, and a question/cliffhanger ending.

## Ladder (one per video, in this order unless stats say otherwise)
| # | Aspect | What "done well" looks like | Status |
|---|---|---|---|
| 1 | Characters with emotion | Hero + rivals get faces (eyes, brows, mouth), arms/legs, poses, sweat/anger marks. Rivals are personified concepts with name tags (EXCUSES, COMFORT, EGO, TALENT, THE COUCH...). | DONE 30 Nov (coworkers Short; toolkit in episodes/2026-11-30-coworkers/code/render.py) |
| 2 | Always-moving counter / HUD | A persistent on-screen meter for the whole video (DAY 1→365, HOURS, KG, FUEL %, $), changing at every beat and ending at a payoff number. | DONE 1 Dec (day-99 Short: DAY/RESULT/WALL HUD; code in episodes/2026-12-01-day99/code/render.py) |
| 3 | One continuous world | A single illustrated setting (rooftop / gym / office at night / engine) with lights, weather and time-of-day lighting shifts to show progress. No slide-style scene swaps. | DONE 6 Dec (fire Short: one night hill, rain/wind/dark/gold dawn) |
| 4 | Story arc | Question hook → rivals mock → low point (rain, doubt labels) → turning line → letter-by-letter name reveal → cliffhanger question ending that sets up a series. | DONE 7 Dec (climb Short DoQLD9eGmO4: storm low point, typed turning line, DISCIPL___ reveal, red-eyed figure cliffhanger; code in episodes/2026-12-08-goup/code) |
| 5 | Character dialogue | Short dialogue boxes with a speaker tag ("EXCUSES: Tomorrow."), fewer full-sentence captions; voiceover stays as narrator. | DONE 8 Dec (Jan-1 REFLECTION -eU2FDWwKWI: dialogue boxes w/ speaker pills + own Kokoro voices; code episodes/2026-12-08-jan1/code) |
| 6 | Sound punch | Music-driven mix with hits on every counter jump and reveal; louder, punchier SFX (keep the voice clear). | DONE 8 Dec (ice GRAPHIC: crack/splash/tap/shutter/wind synth SFX; code episodes/2026-12-09-ice/code/audio.py) |
| 7 | Format test: tournament | "WHO SURVIVES?" elimination of personified habits/emotions, with viewers guessing the winner. | DONE 9 Dec (ring REFLECTION: fighter cards + records, GUESS-THE-WINNER bracket, K.O.s, ??? → YOU reveal; code episodes/2026-12-09-ring/code) |
| 8 | Series payoff | Part 2 of the climb cliffhanger ("WHO IS IT?" — viewers guessed OBSESSION): answer the guesses, name the commenters' guess on screen, end on a new question. | DONE 10 Dec (obsession Part 2: guess comments on screen, PIP recap of Part 1, YOU WERE RIGHT reveal, burnout twist, poll + Part 3 cliffhanger; code episodes/2026-12-10-obsession/code) |
| 9 | Thumbnail + first-second test | Set cover.jpg as the real thumbnail via Windsor update_video_thumbnail and A/B the frame-0 wording (question vs. number); judge by views in the first 48 h. | IN PROGRESS: thumbnail set via Windsor on wqpHXga_6J4 (10 Dec); next: A/B frame-0 wording |
