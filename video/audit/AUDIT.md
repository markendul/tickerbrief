# TickerBrief demo video - audit (Dec 5, 2026)

## RE-RENDER Dec 5, 2026 - em dash removal - ALL PASS

Reason: the first render's scene B showed "TICKERBRIEF - ANALYST" with an em dash
(verified in a frame extracted from the old file at 12 s). The user has a hard rule:
never use the em dash character anywhere. The parent had already replaced every em
dash with a plain hyphen in all .md/.py/.txt sources; this re-render rebuilds the
video from those fixed sources.

- Render inputs verified em dash free (byte-level grep for U+2014 and U+2013):
  video/render_video.py, video/voiceover_script.py, video/seg_*.txt - zero matches.
- Pipeline: exact same as the first render - `python3 video/render_video.py
  video/silent.mp4` (2,612 PIL frames, 30 fps, libx264 crf 20) then
  `ffmpeg -i video/silent.mp4 -i video/voiceover_full.mp3 -c:v copy -c:a aac
  -movflags +faststart demo-video.mp4`. Voiceover mp3s NOT re-recorded (script
  text has no em dash; spoken audio unchanged).
- New file: demo-video.mp4 - 87.07 s, 1280x720, H.264 + AAC, 2,884,015 bytes,
  sha256 0cd27b60503309495f8483f29c3b11137632acd372f65531cb492022c0cfd834.
  Old file (with em dash) backed up to /tmp/tb-audit-old/demo-video-OLD-emdash.mp4.
  Duration differs from the first render by 0.02 s (87.05 -> 87.07) because the
  mux now runs to the video length (2,612 frames / 30 fps); audio is 87.05 s.

### (a) Voiceover transcription check - PASS
- Tool: faster-whisper 1.2.1, tiny model, full track (~/workspace/.venv-whisper),
  transcript saved in video/audit/transcript-v2.txt.
- Transcript matches video/voiceover_script.py on every number and claim. Same
  ASR renderings as the first audit, not TTS errors: "chain link" = Chainlink,
  "arrow drum" = Aerodrome, "decks" = DEX, "24.7" = 24/7, "1343WIB" = 13:43 WIB,
  "and AI" = "an AI", "agente" = Agentic. All spoken numbers verified: NVDA NAV
  134.08 / DEX 134.24 / +0.12%; TSLA NAV 405.88 / DEX 408.96 / +0.76%; date
  Dec 5, 2026, 13:43 WIB. Closing "TickerBrief. Base Stocks Maxxing Season.
  Agentic Stock Finance." IS captured this time ([82.4-86.3]).

### (b) Frame inspection - PASS, no em dash on any frame
- 9 frames extracted from the final muxed file (3, 10, 22, 30, 45, 55, 65, 75, 84 s)
  in video/audit/frame_v2_*s.png; all 9 visually inspected.
- The fixed frame (10 s, scene B) now reads "TICKERBRIEF - ANALYST" with a plain
  hyphen. No em dash appears in any inspected frame. Render-time guarantee: the
  only on-screen text source is video/render_video.py, which contains zero em
  dash bytes (verified), so no frame can contain one. (No tesseract on this VM,
  so no programmatic OCR was possible; the byte-level source check plus 9/9
  visual frames is the evidence.)
- No typos, no overflow in any frame. Terminal scene (30 s) shows the verbatim
  live output lines; NVDA card marker sits at +0.12%, TSLA marker past the
  +0.5% band at +0.76%.

### (c) Number verification - PASS
- Re-checked against reports/2026-12-05-134346-NVDA.md,
  reports/2026-12-05-134351-TSLA.md, reports/2026-12-05-134242-brief.md:
  NVDA NAV $134.07948788 (updated 2026-12-04 23:01:48 UTC), DEX $134.24, gap
  +0.12%, Verdict Neutral, liquidity $2,355,546, 24h change -6.84%; TSLA NAV
  $405.884 (updated 2026-12-04 23:10:36 UTC), DEX $408.96, gap +0.76%, Verdict
  Neutral, liquidity $126,340, 24h change -1.34%; brief AAPL +0.05%, MSFT
  +0.18%. All on-screen figures match. No figure invented.

---

# TickerBrief demo video - audit (Dec 5, 2026) - FIRST RENDER (superseded by re-render above)

Video: ../demo-video.mp4 - 87.05 s, 1280x720, H.264 + AAC, 2.8 MB.

## Live runs used (fresh, performed for this video)
- NVDA: `python3 agent/tickerbrief.py report NVDA`, checked 2026-12-05 13:43:46 WIB / 06:43:46 UTC
  -> reports/2026-12-05-134346-NVDA.md ; raw terminal output: video/live-nvda.txt
- TSLA: `python3 agent/tickerbrief.py report TSLA`, checked 2026-12-05 13:43:51 WIB / 06:43:51 UTC
  -> reports/2026-12-05-134351-TSLA.md ; raw terminal output: video/live-tsla.txt

## (a) Voiceover transcription check - PASS (with ASR-artifact notes)
- Tool: faster-whisper tiny (full track) + base model (seg F re-check), installed in a venv
  (venv removed after audit to save 395 MB; transcript kept in audit/transcript.txt).
- Full-track tiny transcript matches the script in video/voiceover_script.py on every
  number and claim. Differences are ASR renderings, not TTS errors:
  "chain link" = Chainlink, "decks" = DEX, "arrow drum" (tiny) = Aerodrome,
  "24.7" = 24/7, "1343 WIB" = 13:43 WIB, "an AI" heard as "and AI".
- Tiny model dropped the closing "TickerBrief." at a segment boundary; base-model
  re-transcription of seg_f.mp3 confirms it IS spoken:
  "[19.5-22.1] ticker brief, base stocks maxing season, [22.1-23.7] agentic stock finance."
- All spoken numbers verified: NVDA NAV 134.08 / DEX 134.24 / +0.12%; TSLA NAV 405.88 /
  DEX 408.96 / +0.76%; date Dec 5, 2026, 13:43 WIB.

## (b) Frame inspection - PASS
- 9 frames extracted from the final muxed file (3, 10, 22, 30, 45, 55, 65, 75, 84 s)
  in video/audit/frame_*s.png; 7 visually inspected, all readable, no typos, no overflow.
- Fixes applied before final render: (1) title-scene ticker tape overlapped the footer
  timestamp - footer removed from scene A; (2) gap-bar marker used gap/100 instead of
  gap, pinning both markers near 0% - fixed, TSLA marker now sits past the +0.5% band
  at +0.76% and NVDA at +0.12% (verified in end-frame renders).

## (c) Number verification - PASS
Every on-screen figure checked against the two fresh report files above:
- NVDA: NAV $134.07948788 (updated 2026-12-04 23:01:48 UTC), DEX $134.24, gap +0.12%,
  Verdict Neutral, liquidity $2,355,546 (deep), 24h change -6.84%.
- TSLA: NAV $405.884 (updated 2026-12-04 23:10:36 UTC), DEX $408.96, gap +0.76%,
  Verdict Neutral, liquidity $126,340, 24h change -1.34%.
- All gaps labelled "DEX vs frozen Friday NAV"; verdicts capped at Neutral per the
  agent's frozen-NAV rule. No figure invented; TSLA DEX moved $408.94 (13:42 run) to
  $408.96 in this fresh run and the video uses the fresh $408.96 / +0.76%.

## Notes / limitations
- No headless Chromium is installed on this VM, so frames were rendered with PIL
  (2,612 frames at 30 fps, piped to ffmpeg) instead of HTML/Chromium. Animation is
  real frame-by-frame motion: typing terminal, scrolling ticker tape, sliding cards,
  growing gap bars, moving DEX dot/wave, fading closing overlay.
- Voiceover: /opt/hatch/bin/tts, single voice, speed 112 (85.55 s of speech in 87.05 s video).
- Scene/audio sync: each scene length equals its measured TTS segment length; NVDA
  numbers are spoken inside the NVDA scene, TSLA numbers inside the TSLA scene
  (worst boundary overrun ~0.1 s).
