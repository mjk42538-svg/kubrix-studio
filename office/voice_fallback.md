# Free voice fallback (RUNBOOK 2b) — chosen 2026-12-01 by the TrazoMental run
- Engine: Kokoro-82M via `kokoro-onnx` (pip), weights from GitHub releases (thewh1teagle/kokoro-onnx model-files-v1.0:
  kokoro-v1.0.int8.onnx + voices-v1.0.bin). License: Apache-2.0 (commercial use OK). No huggingface needed.
- TrazoMental (Spanish): voice `em_alex`, lang `es`. Generated LINE BY LINE with per-line speed 0.85–1.1 (slower on punchlines,
  faster on lists) and real pauses 0.2–0.6 s between lines. Script: trazomental/episodes/_shared/voice.py (+ lines_<slug>.json format:
  [text, speed, pause_after]). Write numbers as words. Avoid English words (e.g. "scroll") — espeak Spanish mispronounces them.
- Checked 1 Dec: ElevenLabs Scribe transcribed both takes word-perfect (intelligible, clear Castilian), but Scribe on an UPLOADED file
  cost ~250–290 credits each (estimate said ~14) — don't use it for QA; voice.py already writes proportional word timings that are
  within ~0.1–0.3 s.
- NOMOREEXCUSES / Kubrix (English): not chosen yet — README suggests am_puck / am_echo / am_michael / am_fenrir.
