# House style from 6 Dec 2026: "stickman night" + daily format alternation (user order, 6 Dec 2026)
The user sent 4 reference Shorts (contact sheets ref_stickman6dec_1..4.jpg, 1 frame/s) and said: make the next videos in this style,
characters as similar as possible, and ALTERNATE: one video a reflection with a voiceover that explains it, the next one more
graphic / demonstrative like the stickman references. Make it immersive, easy to get pulled into (dopamine), and suggest a
TikTok sound + a YouTube Shorts sound for every video. Applies to NOMOREEXCUSES (and replaces kinetic_red.md there).

## The 4 references
1. (14 s, @stickrigged) Night street, moon with rays, gray stone ground. White stickman holds an umbrella upside down collecting
   rain while a gray stickman with a normal umbrella laughs "HA HA" at him; then the white one drinks the water / sells a glass,
   the gray one ends up begging. Loop: cut back to the rain shot. No voice, no captions, sound only.
2. (18 s, @trapzd.true) Pure black, three pull-up bars labelled MOTIVATION / DISCIPLINE / OBSESSION. Motivation drops and walks
   off ("Hell nah."), Obsession goes crazy fast then collapses / bleeds, Discipline keeps steady reps the whole time. No voice.
3. (25 s, German, @moneytalks638) Dark staircase, spotlight cones. Header "WER KOMMT OBEN AN?" (who reaches the top?).
   Labelled stickmen MOTIVATION, TALENT, EGO (crown), DISZIPLIN climb; obstacles in red ("KEINE LUST", "ZWEIFEL",
   "RÜCKSCHLAG" crosshair) knock them out; MORGEN sits on a step sleeping. Discipline turns warm GOLD under a golden light and
   walks past everyone. Ending typed in monospace: "DISZIPLIN RENNT NICHT. SIE HÖRT NUR NICHT AUF." (gold second line).
4. (26 s, @youcookit0) White line-art castle towers on black. HYPE, EGO, TALENT, DISCIPLINE each dig down their own shaft.
   Big "DAY 1 → 365" header. Hype buried day 6, Ego eaten by a red monster, Talent sits on his gold early and stops; Discipline
   (turns red, keeps digging) hits a sea of GOLD on day 365. Final recap shows each with its "DAY n" tag.

## Visual rules
- Thin-LINE stickmen (round filled head, line body/limbs, round caps), white = the hero/active, gray = eliminated/NPC.
  Small bold caps label above each one (HYPE, EGO with a gold crown, TALENT with sparkles, MOTIVATION, DISCIPLINE).
- Dark night set: moon with rays, rock silhouettes, gray stone ground band with cracks; or pure black line-art.
- One persistent header: monospace question ("WHO'S STILL BURNING ON DAY 365?") + a big moving DAY counter.
- Elimination story: each rival fails at a visible moment (rain, wind, sleep, doubt words in red), turns gray, leaves.
- The winner becomes GOLD with a warm glow; the frame warms up. Payoff = 2 typed monospace lines, the 2nd in gold.
- Laughing NPCs "HA HA", tiny speech lines ("LET'S GOOO!", "UNFAIR!!", "I'll catch up..."), red crosshair/doubt words.
- Frame 0 = cover: 2–3 huge Anton words (white + gold) + a red arrow at the hero, scene already moving, boom SFX.

## Alternation (one format per day; when two Shorts are made in one run, make one of each)
- GRAPHIC day: no narration (or 1–2 words), 25–35 s, music-driven, elimination/journey with a DAY counter, labels + tiny
  dialogue, gold payoff + "WHICH ONE ARE YOU?" comment question, loopable end (fade back to the frame-0 look).
- REFLECTION day: voiceover (ElevenLabs Titan, or the free voice) explains one counterintuitive idea, 45–55 s, same stickman
  world acting it out scene by scene, karaoke captions (Anton, key words gold), a STREAK/DAY HUD, comment CTA, loop line.
- Log which format was used in used.md; the next video takes the other one.

## Sound
- Graphic: our own synthesized dark trap/piano bed (Am-F-C-G, 808 + claps + hats), drop to heartbeat at the low point,
  riser into the payoff, boom + major-key lift on the gold moment; hiss/thump on every elimination, ticks on the counter.
- Reflection: same bed ducked ~6 dB under the voice, whoosh on every scene change, pops on key words.
- Every upload.md + user message lists 1 TikTok sound + 1 YouTube Shorts sound to add in the app when posting by hand
  (we can't put copyrighted tracks in the file).

## Code
- Graphic template: office/nomoreexcuses/episodes/2026-12-06-fire/code/render.py (stick(), flame(), labels, bubbles, DAY header,
  weather, gold bloom) + audio.py. ~40 s render for 31 s.
- Reflection template: episodes/2026-12-07-onepushup/code/render.py (imports the fire kit; pushup(), crowd(), karaoke captions,
  STREAK HUD) + voice_en.py (Kokoro line by line) + audio.py (ducked bed).
