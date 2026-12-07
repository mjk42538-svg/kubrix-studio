# NEXT Kubrix episode — ready-to-build plan (written 6 Dec 2026 on user feedback)
User (6 Dec, evening): "For the next video change the background music and make it like all the videos of this niche,
also make the plot 1000 times better." → Build THIS script next (standalone; Snow Clones P2 waits one more day).

## Title: "Every Lie Sticks to Your Back… My Mom Had Just One"
Source idea: r/WritingPrompts-style "your lies become visible" premises; our story, characters and twist are original.

## Why this plot is stronger than "Swipe" (checklist every new plot must pass)
1. Line 1 is a MYSTERY the viewer needs answered (what does Mom's note say?) — the answer comes at ~60%, not at 2 s.
2. A world RULE that is visual and instantly clear (sticky notes on backs; everyone can read yours except you).
3. Three COMEDY examples that escalate (Henderson 40 notes → mayor mummy → dad's notes flapping like wings).
4. The narrator's SETUP line that pays off at the end ("I don't lie. Ever.").
5. An EMOTIONAL core with a real person (Mom gave him the last slice for 11 years: "I already ate").
6. A CATHARSIS beat (burnt pancakes, she eats them all, the note peels off and flies away).
7. A CALLBACK TWIST that flips the setup (his back is covered in notes that all say "I don't lie").
8. A comment question everyone can answer about themselves ("What lie is on YOUR back?").

## Script (Kokoro am_puck, lines.json format [text, speed, pause])
[["My mom has had the same lie stuck on her back for eleven years.", 1.0, 0.25],
 ["Tonight, I finally read it.", 0.9, 0.45],
 ["In my town, every lie you tell sticks to your back. As a sticky note.", 1.08, 0.15],
 ["Everyone can read it... except you.", 0.95, 0.35],
 ["Mr. Henderson has forty. They all say: I love my wife's meatloaf.", 1.1, 0.3],
 ["The mayor has so many, he looks like a mummy. I will fix the roads.", 1.12, 0.3],
 ["My dad's notes flap like wings when he walks. I'm not lost. I'm not lost. I'm not lost.", 1.12, 0.35],
 ["Me? Zero. I don't lie. Ever. It's kind of my thing.", 1.05, 0.35],
 ["But Mom only ever had one. Old. Yellow. She never let anyone stand behind her.", 1.0, 0.35],
 ["Tonight she fell asleep on the couch. So I tiptoed behind her.", 0.98, 0.5],
 ["It said: I already ate.", 0.85, 0.6],
 ["And I remembered. Every pizza night. The last slice. Take it, sweetie. I already ate.", 0.95, 0.4],
 ["Eleven years. She was giving me her dinner.", 0.88, 0.5],
 ["So I made her pancakes. They were burnt. She ate every single one.", 1.0, 0.35],
 ["And the note peeled off, and flew away.", 0.92, 0.5],
 ["Then I walked past the mirror. My back was covered. Hundreds of notes.", 1.05, 0.3],
 ["In my handwriting. They all said: I don't lie.", 0.92, 0.45],
 ["What lie is on your back? Comment it. Follow, before yours show up.", 1.08, 0.3]]

## Shots / props (reuse sets: street, Henderson's, City Hall, living room)
- Sticky note = small yellow box (0.9 x 0.9 x 0.03, plastic '#ffe45c', text via WD.textTex) parented to the rig's torso back
  (check rig.js for the chest/waist bone; offset z ≈ -0.75). Notes flutter (rotation.x noise). Old note: '#e8c86a', curled corner.
- Hook (frame 0): over-the-shoulder of Mom asleep, ONE yellow note on her back, Benny's hand reaching; cover "MOM'S ONE LIE" + red arrow.
- Henderson: 40 notes on his back, wife (new rig) serving meatloaf, he gives thumbs up, a new note POPS on (pop SFX).
- Mayor: covered head to toe (≈200 notes) at the podium, a pigeon-flutter of notes when he talks; tag "NOTES: 1,204".
- Dad walking: notes on his back flap like wings (rotate in sync, sin), he passes the same house twice; tag "I'M NOT LOST x312".
- Benny CU, clean back, smug: "I don't lie. Ever." (note: give a tiny 'ding' SFX — the viewer should remember this line).
- Mom flashback montage (warm, desaturated + vignette): pizza box, last slice slid to Benny, Mom smiling "I already ate".
- Reveal: extreme CU of the note "I ALREADY ATE" (handwritten font), music drops to piano only.
- Pancakes: burnt black stack (reuse PLATE idea with dark discs), Mom eats, smiles; note peels off and floats up past the window.
- Mirror: a framed plane; fake reflection = a second Benny rig behind the frame facing the camera; when he turns, his reflected
  back shows ~150 notes. CU of notes: "I DON'T LIE" ×many. Hit + comedic sting. End card "WHAT LIE IS ON YOUR BACK?".

## Music cues (new niche bed: shorts/bear/music_niche.py)
[[0,"mystery"],[<rule>,"playful"],[<Mom only ever had one>,"mystery"],[<It said>,"emotional"],[<pancakes>,"hopeful"],[<mirror>,"creepy"],[<What lie>,"playful"]]
