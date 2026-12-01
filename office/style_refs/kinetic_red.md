# House style from 2 Dec 2026: "kinetic red" (user order, 1 Dec 2026)
The user sent a reference Short and said: "Take this type of video as reference for next ones."
Applies to BOTH motivational channels (NOMOREEXCUSES in English, TrazoMental in Spanish) from the next video on.
Contact sheets: ref_wakeup_kinetic_sheet.jpg (1 frame/s, 73 s) and ref_wakeup_kinetic_first8s.jpg (4 frames/s, first 8 s).

## What the reference is
A 73 s TikTok (labelled AI-generated) "WAKE UP!" rant: a drill-sergeant voice yelling at the viewer to stop hitting snooze.
It's not a story with a hero. It's the viewer being yelled at, line by line, each line acted out by ONE big icon.

## Visual rules (copy these)
- **Palette:** only three colours: black (#0B0B0B with a dark-red radial vignette), blood red (#E3141B), and cream/off-white (#F2EEE6).
  Whole-frame colour flips at punch lines (black → full red → cream). No other colours.
- **Type IS the video:** huge condensed bold sans (Anton / Bebas Neue / League Gothic style, all caps), 120–300 px.
  Words appear ONE AT A TIME as they are spoken, building the line on screen ("DON'T" → "DON'T YOU" → "DARE" big red → "TOUCH THAT" small).
  Mix sizes in a line: filler words small and white, the punch word giant and red. Words slam in (scale 1.3 → 1, slight blur/shake),
  letters sometimes stagger/rotate in (P-I-E-C-E falling). Text sits left-aligned or wrapped around the icon, not in a caption bar.
- **One icon per line, centred, flat vector:** alarm clock shaking (red bells), a giant screaming mouth with teeth (the "I SAID WAKE THE F*CK UP!"
  words inside it), a finger hovering over a SNOOZE button that turns into a red LOSER button, closed eyes, a blanket, a foot on the floor,
  an EXCUSES paper shredder eating notes ("I'm tired", "It's so warm"), a bed tilting into a slide, a giant red boot kicking a stickman,
  an eye with a phone inside it (scrolling), a boxing ring where YOU lose to a pillow with a face, a stickman holding LATE / HUNGRY / STRESSED signs,
  a clapperboard "BAD DAY — PRODUCED BY YOU", a boiling kettle, a night sky where your plans are constellations (RUN / STUDY / BUILD),
  an auction gavel "YOU SOLD IT ALL FOR 10 MORE MINUTES", a phone alarm 06:00 "SNOOZE: NEVER", a countdown 1-2-3 in a red circle,
  a stickman with arms up in a red sunburst, a notification "FOLLOW." + "Tomorrow's lie: ... IS WORSE."
- **Stickmen are tiny supporting props** (thin lines), never the star. The viewer ("YOU") is the subject.
- **Cut every ~1–1.5 s** (a new icon or a colour flip on every sentence). Constant motion: shake, zoom-punch, radial lines on hits.
- **Frame 0:** the loudest image already moving: "WAKE [clock] UP!" with the clock ringing. Big title = the cover.

## Script/voice rules
- Second person, imperative, angry coach: short commands and insults to excuses ("You lazy piece of sh*t." "Nobody gives a sh*t." "Get the f*ck up!").
- Structure: 1) wake-up slap (0–6 s) 2) call out each excuse and destroy it (shredder, "Oh, you're tired?") 3) show the cost (you lose the
  first fight to a pillow, the day goes late/hungry/stressed, "you made it a bad day") 4) what you gave away ("last night you had plans... this
  morning you sold it all for 10 more minutes") 5) the concrete order for tomorrow (set the alarm at 06:00, count to three, stand up)
  6) ending: countdown + "GET THE F*CK UP!" then a FOLLOW card with a loop/cliffhanger line ("Tomorrow's lie is worse").
- **Swearing (user decision, 1 Dec 2026): censored, like the reference.** On screen: SH*T, F*CK, A*S, DUMBA*S, BULLSH*T (asterisk in the
  middle, red). In the voice: never say the full word. Either a short bleep SFX over it, or a softened spoken form ("eff", "freaking").
  TrazoMental: same rule in Spanish (M*ERDA, J*DER, C*BRÓN on screen; voice softened, e.g. "joder" → bleep). Never slurs, never at a group of people
  — insults are only aimed at laziness/excuses/the viewer's snooze habit.
- Length 45–75 s (the reference is 73 s and holds because of the cut rate). Voice: yelling/intense ElevenLabs tags ([shouting], [angry], [intense]),
  or the most aggressive free voice when on the fallback.
- Keep our proven rules: line 1 is the most shocking line, ONE arguable claim, a comment trigger, ONE natural follow line, a loop/cliffhanger end.

## Sound
- Loud: alarm ring at frame 0, whoosh + impact on every word slam, bass hit on every colour flip, bleeps on censored words,
  record-scratch / silence before the punch line, a driving trap/drill beat under the voice. Voice stays on top (duck the beat ~6 dB).

## How to build it (pycairo renderer)
- New template: kinetic words engine = for each phrase, words pop in at their Scribe timestamps into a layout box; each phrase has
  (bg colour, icon function, layout). Icons are simple cairo vector drawings (circles, rounded rects, lines) in the 3-colour palette.
- Reuse align3.py timing (word-level times) — every word needs exact timing since the type IS the edit.
- Font: Anton (npm @fontsource/anton → ttf via fontTools, like Luckiest Guy) or Bebas Neue; Spanish needs the latin-ext subset for Ñ/accents.
- Never copy the reference's lines, icons in the same order or its ending text; same STYLE, our own scripts and topics (rotate topics per growth_rules tip 2).
