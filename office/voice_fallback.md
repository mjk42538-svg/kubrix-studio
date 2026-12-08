# Free voice fallback (RUNBOOK 2b) — chosen 2026-12-01 by the TrazoMental run
- Engine: Kokoro-82M via `kokoro-onnx` (pip), weights from GitHub releases (thewh1teagle/kokoro-onnx model-files-v1.0:
  kokoro-v1.0.int8.onnx + voices-v1.0.bin). License: Apache-2.0 (commercial use OK). No huggingface needed.
- TrazoMental (Spanish): voice `em_alex`, lang `es`. Generated LINE BY LINE with per-line speed 0.85–1.1 (slower on punchlines,
  faster on lists) and real pauses 0.2–0.6 s between lines. Script: trazomental/episodes/_shared/voice.py (+ lines_<slug>.json format:
  [text, speed, pause_after]). Write numbers as words. Avoid English words (e.g. "scroll") — espeak Spanish mispronounces them.
- Checked 1 Dec: ElevenLabs Scribe transcribed both takes word-perfect (intelligible, clear Castilian), but Scribe on an UPLOADED file
  cost ~250–290 credits each (estimate said ~14) — don't use it for QA; voice.py already writes proportional word timings that are
  within ~0.1–0.3 s.
- NOMOREEXCUSES (English), chosen 6 Dec 2026: voice `am_fenrir`, lang `en-us`, line by line, speed 0.85–1.1, pauses 0.05–0.45 s.
  Script: nomoreexcuses/episodes/2026-12-07-onepushup/code/voice_en.py (+ lines.json). Note: the model loader expects ~/kokoro/ (symlink it).
- Kubrix (English), chosen 2026-12-06: voice `am_puck` (youngest/most energetic US male), lang `en-us`, same line-by-line method
  (shorts/swipe/voice_kokoro.py + lines.json, VOICE env var). Speeds 0.88–1.12; ~190 words = ~55 s. Writes work/timing.json
  directly (skip timing.py / voice_v2.py); then envelope.py audio/voice.wav.
- Sign-up TTS sites (user asked 6 Dec): a cloud run has no browser and no inbox, so it can't create accounts; free tiers of
  hosted TTS mostly forbid commercial use or need a card. Safest free path stays Kokoro (no account). If the user creates an
  account themselves (e.g. Microsoft Azure Speech free F0 tier) and adds the key/connector, a run can switch to it.

## 2026-12-06 (TrazoMental)
- User asked for a non-ElevenLabs voice. Edge TTS (speech.platform.bing.com) is blocked here. Flashloop (user's account) gemini-3-8-flash-lite-voiceover,
  voice Charon, Spanish style prompt: 886 credits for 886 chars (1/char), 64 s take — but the file can't be downloaded until the user allows cdn.flashloop.app.
  Today's video used Kokoro em_alex again.

## 2026-12-06 — user order for the NEXT videos: a safe ElevenLabs alternative with free signup credits
Chosen: **Microsoft Azure AI Speech, free tier F0** (500K neural characters/month, renews monthly, no charge on F0; big trusted vendor;
Spanish-Spain neural voices). Voice for TrazoMental: `es-ES-AlvaroNeural` (male, Castilian), SSML <prosody rate> per line + <break> pauses.
Claude cannot sign up itself (no browser/email in the cloud runs). The user has to: 1) create the free Azure account + a Speech resource on tier F0
(region West Europe), 2) allow the domain `westeurope.tts.speech.microsoft.com` in claude.ai Settings → Capabilities, 3) give Claude the key
(it is added to the scheduled task's prompt, never committed to git).
Run rule: if the prompt contains AZURE_SPEECH_KEY and the domain answers, voice = Azure es-ES-AlvaroNeural via REST
(POST https://westeurope.tts.speech.microsoft.com/cognitiveservices/v1, headers Ocp-Apim-Subscription-Key, Content-Type application/ssml+xml,
X-Microsoft-OutputFormat riff-24khz-16bit-mono-pcm), one take, timings from silence detection per line. Otherwise Kokoro (2b).
ElevenLabs credits reset on 23 Dec 2026 (starter plan, 40K/month).

## 2026-12-07 (TrazoMental)
- ElevenLabs 4 credits left (resets 23 Dec). No AZURE_SPEECH_KEY in the task prompt; westeurope.tts.speech.microsoft.com and cdn.flashloop.app still 403 at the proxy.
  Used Kokoro em_alex for both Shorts (lines × speed 1.07, pauses × 0.8 → ~59 s each).

## 2026-12-07 — Kubrix dialogue voices (Kokoro, remake of The Hush)
Narrator am_puck; quoted lines in their own voice via the 4th field of lines.json ([text, speed, pause, voice, shown_text]):
Dad am_michael · Mayor am_fenrir · Mia af_sky. Script: shorts/hush2/voice_kokoro.py (writes word timings with the voice → captions coloured per speaker).

## 2026-12-08 (NOMOREEXCUSES)
- ElevenLabs 4 credits left. Kokoro am_fenrir narrator + dialogue voices am_puck (crowd), am_michael (friend), am_echo (hero) via lines.json fields 4/5 (episodes/2026-12-08-jan1/code/voice_en.py).
