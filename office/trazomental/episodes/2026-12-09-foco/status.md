# Status (9 Dec 2026)
- Built + QA checked (59.4 s, ElevenLabs Salva, word-by-word captions on real timings). out/trazomental_foco.mp4 (not in git).
- Upload REFUSED 14:2x Madrid: Windsor "daily YouTube upload limit for this team: 1 upload a day, 0 remain" (another channel's run used it before 14:00).
- Hosted copy (until the uploads branch is next force-pushed): https://raw.githubusercontent.com/mjk42538-svg/kubrix-studio/uploads/trazomental_foco.mp4
- File sent to the user for a hand-upload (title/description/tags in upload.md; schedule 21:00 Madrid).
- PENDING queue for TrazoMental's next Windsor slot (check the channel list first — the user may hand-upload): this Short (best: ElevenLabs voice), then 2026-12-08-esperanza, then 2026-12-08-bannister.
- Re-render: `python3 code/prep_audio.py 59.5` → `python3 code/audio.py` → `python3 code/scenes.py out/p1.mp4 0 892` + `... out/p2.mp4 892 1783` → concat + mux mix.wav (copy work/voice_raw.mp3 to audio/ first; work/words_raw.json is committed).
