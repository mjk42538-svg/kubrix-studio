# Kubrix Studio — daily runbook (read fully before acting)

Three YouTube channels, one Short per channel per day, all published at **21:00 Europe/Madrid**
(= 20:00 UTC in winter; 3 pm US Eastern). The user approved daily auto-publishing in writing (26 Nov 2026).

| Channel | Windsor account | Language / audience | Format |
|---|---|---|---|
| Kubrix (@mjk-m2m) | youtube `123744` | English, US kids/teens | Roblox-style 3D story series (this repo's engine) |
| NOMOREEXCUSES | youtube `126748` | English, US/UK | motivational Short (skill `viral-stickman-video-ingles`) |
| TrazoMental | youtube `126750` | Spanish, Spain | motivational Short (skill `viral-stickman-video-es`) |

## 0. Setup (every run starts in a fresh workspace)
1. Attach and clone the repo: `add_repo` owner `mjk42538-svg`, repo `kubrix-studio`, access `push`; then
   `git clone --depth 1 https://github.com/mjk42538-svg/kubrix-studio /home/claude/kubrix-studio`
2. `ln -sfn /home/claude/kubrix-studio/shorts ~/shorts`
3. `cd ~/shorts/bear && npm i three@0.160.0 playwright-core @fontsource/luckiest-guy` (then `for p in ~/shorts/*/; do ln -sfn ~/shorts/bear/node_modules $p/node_modules; done`)
4. `pip install --break-system-packages -q numpy pillow fonttools brotli`
5. Chrome must exist at `/usr/bin/google-chrome` (used by render.mjs).

## 1. Before making anything
- Read `office/<channel>/channel.md`, `lessons.md`, the last lines of `used.md`, `stats/log.md`.
- **Credits:** call ElevenLabs `account_get_usage`. Each Short costs ~1,200–1,400 credits.
  If fewer than 1,500 remain: do NOT use ElevenLabs. Switch to the FREE fallback (section 2b) and keep producing; mention it in the summary.
  Never call creative_generate_speech twice for the same line (each call charges).
- Retention: pull yesterday's numbers with Windsor `get_data` (youtube, the channel's account) and log them; write 1–3 lessons when the data supports them.

## 2. Voice (ElevenLabs connector)
- `creative_generate_speech`, model `eleven_v4` (supports [tags]), `generations_count: 1`.
- Voices: Kubrix + TrazoMental → **Salva** `hyKxCTlAqtnW188CgltM` (Kubrix in English, TrazoMental in Spanish).
  NOMOREEXCUSES → the voice saved in `office/nomoreexcuses/channel.md` (if empty: pick a deep, intense English motivational voice with `creative_list_voices`, save its id there, and always reuse it).
- Wait ~30 s, then `creative_get_generations` → `full_res_url` → `curl -sL -o audio/voice.mp3 "<url>"`.
  Needs the domain `elevenlabsusercontent.com` allowed (Settings → Capabilities). If curl gets 403: tell the user that domain must be allowed, and stop.
- Scripts: 60–75 s (≈1,100–1,300 characters). Line 1 = the strangest moment. Joke/beat every 3–5 s. End with a cliffhanger / "Part N+1. Follow so you don't miss it." (Kubrix) or a strong loop line (motivational).

## 2a. TrazoMental voice while ElevenLabs is out (user order 6 Dec 2026)
Read `office/voice_fallback.md` (6 Dec section): use Azure Speech F0 `es-ES-AlvaroNeural` when the task prompt carries the key and the domain is allowed; else 2b.

## 2b. Free voice fallback (when ElevenLabs credits run out; the user approved this)
The user finds flat TTS too robotic, so pick the most EXPRESSIVE free option that works here:
1. Check `office/voice_fallback.md` first: if a previous run already chose and tested an engine, reuse it (same voice every day per channel).
2. Otherwise web-search for the best current free, open-source, expressive TTS whose license allows commercial use (e.g. Chatterbox (MIT, emotion control), Kokoro (Apache-2.0), or newer ones). Only use packages from pip/npm/GitHub releases; never run unknown installers or anything that asks for account credentials.
   Model weights hosted on huggingface.co need that domain allowed in Settings → Capabilities; if the download is refused, use an engine whose files come from GitHub releases (Kokoro works: `pip install kokoro-onnx soundfile` + `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` from github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/; English voices am_puck/am_echo/am_michael/am_fenrir, Spanish em_alex/em_santa).
3. Make it as expressive as possible: generate line by line, vary speed per line (faster for excitement, slower for drama), insert real pauses, and pick the most energetic voice.
5. While on the free voice, motivational channels make 2 Shorts per run (21:00 today + 13:00 tomorrow Madrid); see `office/growth_rules.md` tip 8 (user decision, 30 Nov 2026).
4. Write what you chose (engine, voice per channel, settings, license) to `office/voice_fallback.md` and commit it, and tell the user in the summary that a free voice was used and which.

## 3. Kubrix episode (3D engine)
**USER ORDER 9 Dec 2026 (evening): the NEXT Kubrix video promotes the user's own Roblox game "Conquer the Multiverse" by OMGB044 ("In my town, everybody plays Conquer the Multiverse… except me"). Read `office/kubrix/game_promo.md` FIRST — it overrides the upload order below for that run.**
Series: **Monkey King, 5 parts — COMPLETE** (P1 26 Nov, P2 27 Nov, P3 28 Nov, P4 29 Nov, P5 The Palm 30 Nov; P5 ends on a monk walking up the mountain, which can lead into a Season 2 if the user wants). Next: a new multi-part story (see lessons 12–13: short recaps, strongest possible Part 1). Before building, check the channel's video list in Windsor so you never rebuild a part that is already live. After P5 start a new multi-part original story; the channel hero **Benny** (blue shirt, red scarf, teal hair streak) appears in some episodes.
**Current series: Snow Clones (Benny), started 1 Dec 2026** — project `shorts/snow1/` (sets: street/Henderson/City Hall from `bear/web/world.js`, living room, DOOR set at x=600 built in story.js; `snowman()` + `snowRig()` helpers in story.js). P1 ends with Benny's snow clone at the door: "Let me in. I'm the real Benny." Keep it to 3–4 parts (lesson 14).
**User order 6 Dec 2026:** make Reddit-style story Shorts modelled on the user's reference videos (office/kubrix/episodes/2026-12-06-swipe-power/brief.md has the analysis): find a viral r/WritingPrompts / Reddit premise, adapt it into an original story, and improve ONE aspect per video (log it in office/kubrix/improve.md). Free voice only until ElevenLabs credits reset. Snow Clones P2 is still open (cliffhanger: the clone at the door) — alternate it with standalones.
**USER ORDER 7 Dec 2026 — CHANNEL DIRECTION (overrides the Reddit-story and Snow Clones notes above): every Kubrix video is now a creepypasta/horror story set in our one recurring town, starting with "In my town, there is a creature…" hooks, with big twists or multi-part series that end with the town defeating the creature. Read `office/kubrix/horror_direction.md` FIRST (rules, kid-safe limits, IP line, Series 1 "The Hush" plan). **USER ORDER 7 Dec (afternoon): REMAKE in the architecture of the user's 5 viral references — read `office/kubrix/refs_7dec/analysis.md` FIRST.** Format from now on: complete ~2:00–2:30 episodes (rule hook → examples on townspeople → "since then our town changed" montage → elder's rule/setup → "last night…" personal story with quoted dialogue in distinct voices → clever solution using the setup → resolution → 5–10 s twist sting), a cut every ~2–3 s, single-word captions (no HUDs/cards). "The Hush" was remade as a full episode (`shorts/hush2/`, q-id in episode status.md); its twist ("one of them followed me home") opens the next story. **Every plot passes the 8-point checklist (see `office/kubrix/plan_lies_sticky_notes_UNUSED.md`, top section).**
0. Read `office/growth_rules.md` (Kubrix section; user order 30 Nov 2026) and log a "Growth rules check" in the episode brief.
1. New project `shorts/<slug>/` = copy of the previous part (`web/story.js`, `cast.js`, `mworld.js`, audio script). Shared engine files are symlinks into `shorts/bear/web/`.
2. `python3 timing.py audio/voice.mp3 script.txt --out work` (convert to wav first) → `python3 voice_v2.py` (edit DRAMA word indices) → `python3 envelope.py`.
3. Write shots in `web/story.js` (word-indexed; see Part 1 for every pattern). Preview: `python3 mids.py timing_v2.json` → `node render.mjs stills/a "<frames>"` → `python3 sheet.py stills/a stills/a.jpg 10 220` → LOOK at the sheet; fix blocked cameras, out-of-frame characters, blown-out poofs, too-dark shots.
4. Audio (user order 6 Dec 2026: music like the rest of the niche): MUSIC = `python3 ../bear/music_niche.py work/timing.json music_cues.json audio/music.wav`
   (soft piano / music box / pizzicato / string pads, no kick drums, one mood per act; cues = [[word_index, mood]]). SFX = `audio_<slug>.py` (copy `shorts/swipe/audio_swipe.py`, keep only the sfx part).
   Mix: `MUS=0.22 python3 mix.py audio/voice.wav audio/music.wav audio/sfx.wav audio/mix.wav` (music ≈ -13 dB under the voice, like the references).
5. Render in chunks under 10 min each: `QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-N"` (repeat until done; ~2.4 s/frame).
6. `bash finish.sh "Title" ep.mp4`, then the upload copy: `ffmpeg -i out/ep.mp4 -c:v libx264 -crf 24 -maxrate 6M -bufsize 12M -c:a copy out/ep_upload.mp4` (~26 MB).
7. QA: `ffmpeg -i out/ep.mp4 -vf "fps=1/1.6,scale=180:320,tile=11x6" -frames:v 1 out/qa.jpg` → look at it; fix and re-render bad shots.

## 4. Motivational episodes
**NOMOREEXCUSES from 6 Dec 2026 (user order): style = `office/style_refs/stickman_night.md` (replaces kinetic red there) and ALTERNATE formats: GRAPHIC (no narration, music-driven stickman elimination) ↔ REFLECTION (voiceover). Two Shorts in one run = one of each. List 1 TikTok + 1 YouTube Shorts sound in every user message. If a previous Short is still pending upload (episode status.md), upload it first.**
**House style (user order, 1 Dec 2026), both motivational channels: read `office/style_refs/kinetic_red.md` and build in that style (red/black/cream kinetic typography, one icon per line, ~1 s cuts, censored swearing). The stickman skill still guides script structure; its white-stickman visual system is replaced.**
Use the channel's stickman skill. First research (web search) what motivational Shorts are going viral now in that language; take the structure/angle that made them explode (the "cherry on top": a counterintuitive first line, a shocking stat, a story twist, a loopable last line). Never copy text or footage; write an original script.
**Before scripting, read `office/growth_rules.md` (user order, 30 Nov 2026: follow the Vruuk "Shorts stuck at 1K" tips on both motivational channels) and log a "Growth rules check" in brief.md.**
Then read `office/<channel>/improve.md` (if present) and improve ONE aspect per video as it says (user request, 29 Nov 2026); log the focus in brief.md.

## 5. Upload (all channels)
1. Host the file publicly on the `uploads` branch (keeps the main history small):
   ```
   cd /tmp && rm -rf up && mkdir up && cd up && git init -q && git checkout -q --orphan uploads
   cp <file> . && git add . && git commit -qm upload && git push -f https://github.com/mjk42538-svg/kubrix-studio uploads
   ```
   URL: `https://raw.githubusercontent.com/mjk42538-svg/kubrix-studio/uploads/<file>` (each channel's task pushes only its own file name; force-push replaces the branch, so upload right after pushing).
2. Windsor `execute_action` youtube `upload_video` on the channel's account: `video_url`, `title` (<60 chars, curiosity), `description` (1–3 lines + question for comments + 3–5 hashtags incl. #shorts), `tags`, `made_for_kids: false`, `privacy_status: "private"`, `publish_at: "<today>T21:00:00+01:00"` (if already past 20:30 Madrid, use tomorrow 21:00).
3. Thumbnail trick: design the FIRST frame of every video with the big 2–4 word cover title already on it (Luckiest Guy, white/yellow, black outline) over the hook image, so any auto-picked or user-picked early frame works as the cover. Windsor CAN set thumbnails now (`update_video_thumbnail`, image ≤2 MB from a commit-pinned raw URL; worked on NOMOREEXCUSES 10 Dec) — set cover.jpg right after each upload. It can't pin comments: save `cover.jpg` and the pinned-comment text in the episode folder and list them in the message to the user.
4. Reply to new comments on the channel's videos (Windsor `reply_to_comment`), short, friendly, in the channel's language.

## 6. Save + report
- Episode folder `office/<channel>/episodes/<date>-<slug>/` (brief, script, upload.md, status.md, cover.jpg; NOT the mp4).
- Append to `used.md`. Commit + push to `main` (`git -c push.negotiate=true push`).
- SendUserMessage: channel, title, one-line story, publish time, video URL, credits left, any problem.
