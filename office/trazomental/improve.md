# One improvement per video (user request 29 Nov, repeated 6 Dec 2026)
Each video improves ONE aspect (render, animation engine, titles, captions, retention elements, sound...). Log it here and in brief.md.
- 2026-12-06 · animation engine/look → new "glow noir" engine (user's snake reference): bloom, red radial flashes, camera punch/shake,
  ECG HUD, mono labels, 1–3 word captions. Base for next videos: copy code/engine.py.
- Next candidates: (a) captions: word-by-word slam + per-word highlight synced to real timings; (b) retention: a visible "question" planted at 0–3 s
  and paid off at the end + progress HUD; (c) animation: figure limbs/poses (arms pointing, walking) like the ref's horse/snake motion.
- 2026-12-07 (amedias) · retention → (b) done: "TAREA" progress HUD under the captions that freezes at 99 %, open question at 0 s paid off later, final line cut mid-sentence as the loop.
- 2026-12-08 (bannister) · animation → (c) done: `runner()` limbed figure with run cycle + standing pose, shattering brick `wall()`, `stopwatch()` (2026-12-08-bannister/code/scenes.py).
- Next candidates: (a) captions word-by-word slam with real timings (needs better timings than Kokoro's proportional split — try aligning with silence detection per word); (d) sound: a real music bed with a melody, not just the drone.
- 2026-12-08 (esperanza) · sound → (d) done: melody music bed (plucked piano arpeggios Am–F–G–E → C major at the turning word, 4-note motif) + water SFX (2026-12-08-esperanza/code/audio.py).
- Next candidates: (a) captions word-by-word with real timings (silence detection per word); (e) titles/cover A/B: two cover texts, user picks for the hand-upload.
- 2026-12-09 (foco) · captions → (a) done: word-by-word captions on REAL Scribe word timings (live word springs in on a dark plate, earlier words dim, key words red); code/scenes.py captions() override + code/prep_audio.py.
- Next candidates: (e) titles/cover A/B: two cover texts, user picks for the hand-upload; (f) a recurring series hook ("Efectos que te controlan, nº X") to build return viewers.
