---
name: client-umer
description: Build a complete, licensed, 4K long-form YouTube documentary (Umar Khan golf channel style) from a voiceover MP3 + script — transcribe and align, source licensed stock video and photos, plan a sentence-synced edit list, render 3840x2160/30fps H.264 segments with gold/white Montserrat graphics and animated diagrams, mix ducked CC-BY music under the untouched voiceover, assemble, QC, and deliver with a credits file. Use whenever client Umar (or anyone) sends a new voiceover + script for a documentary-style video.
---

# Client Umer — 4K documentary edit pipeline

This is the exact workflow used to deliver **"Blade vs Cavity Back Golf Irons"** (29:07, 279 shots,
3840x2160, 30 fps, 4.4 GB). Every script that produced it is in `scripts/`, and the full project
data for that video (edit list, shot plan, alignment, asset lists, credits) is in
`examples/blade-vs-cavity/`. Reuse them; do not rewrite from scratch.

## 0. What the client asks for (the "master prompt" rules)

Treat these as hard requirements on every job:

| Rule | How the pipeline meets it |
|---|---|
| Voiceover is never modified | Only mixed with music; VO level is untouched, music ducks under it |
| Licensed assets only | Pexels (Pexels licence), Wikimedia Commons CC BY / CC BY-SA / CC0 / PD, Kevin MacLeod CC BY 4.0, Montserrat OFL. Every asset goes into `credits.md` |
| Named golfer on screen must be the real golfer | Only use a photo whose Commons title/description names that person. If none is licensed, use a blurred golf background + info box (name/stat), never a look-alike |
| No repeated image or clip | `edl_build.py` tracks every `key` used and auto-falls back to an unused clip in the same/nearby category; `qc` step re-checks |
| No stretching | Video and photos are scaled with `force_original_aspect_ratio=increase` + crop. Never `scale=W:H` alone. Vertical clips are excluded (`OKV`: landscape, width ≥ 1280) |
| Stills ≤ 7 s, cut on sentence boundaries | Photos longer than 7 s are split or the next anchor is pulled in; remainder must be ≥ 2.5 s. Diagrams > 7 s get a slow push-in (`push: true`) so nothing is frozen |
| Subtle natural grade | `GRADE = eq=contrast=1.06:saturation=0.94:brightness=-0.025:gamma=0.97,vignette=angle=PI/5.5` |
| Subtle licensed music | Kevin MacLeod tracks at −31 LUFS, crossfaded per chapter, sidechain-ducked by the VO |
| Export | 3840x2160, 30 fps CFR, H.264 High yuv420p BT.709 TV range, AAC 320k 48 kHz, `+faststart`, length = VO length |
| Don't keep asking for confirmation | Work end to end. Only ask before downloading (one yes covers the job), and never for creative micro-choices |

The style reference was `D:\1130_Final.mp4`: gold kicker text over large white ExtraBold
Montserrat, lower-left name captions, centred title cards over a dimmed/blurred shot, rounded
"key box" fact panels, animated counters/bars, and simple gold-on-dark-green technical diagrams.
`gfx.py` measures were taken from that reference at 1080p and doubled (`S = 2`).

## 1. Requirements

- Windows 11, Git Bash + PowerShell. Python 3.11+ run with `python -I`.
- `pip install faster-whisper numpy pillow` (see `requirements.txt`).
- FFmpeg ≥ 7 with libx264 (Gyan full build). NVENC was unavailable (old driver) → CPU libx264.
- `curl` (ships with Windows).
- Font: `assets/Montserrat.ttf` (variable font; `gfx.font()` sets the weight by name).
- Disk: ~60 GB free for stock + segments + final for a 30-min film.

## 2. Project folder layout

Set `DOC_ROOT` to the project folder; every script reads it (falls back to the current dir).

```
<DOC_ROOT>/
  vo.mp3 / Script.txt         client inputs (copy, never edit the VO)
  audio/vo16k.wav             16 kHz mono for whisper
  audio/transcript.json       whisper words
  audio/aligned.json          {"sentences":[{i,p,start,end,text,cov}], "words":[[s,e,w]]}
  audio/mix.wav               final VO + music bed (pcm_f32le)
  stock_pexels/<cat>_<id>.mp4 licensed stock clips (category prefix matters, see §5)
  photos/<key>_NN.jpg         licensed photos + photos/manifest.json (licence, author, URL)
  music/<Track Title>.mp3     Incompetech downloads
  render/edl.json             the edit decision list (one object per shot)
  render/exclude.txt          clip/photo keys rejected during QC (one per line)
  render/dims.txt             "<key> <w> <h>" for every clip (used by OKV filter)
  render/durations.txt        "<key> <seconds>" for every clip
  render/segments/<hash>.mp4  one rendered segment per shot
  render/layers/…             overlay PNGs, render/ts/… TS parts, render/sheets/… contact sheets
  credits.md                  final attribution list
```

```powershell
$env:DOC_ROOT = "D:\Golf Documentary Toolkit\<Video Name>"
```

## 3. Step by step

### Step 1 — Transcribe and align (≈10 min for 30 min audio on CPU)

```bash
ffmpeg -i vo.mp3 -ac 1 -ar 16000 audio/vo16k.wav
python -I scripts/transcribe.py audio/vo16k.wav audio/transcript.json
python -I scripts/align.py audio/transcript.json Script.txt audio/aligned.json
```

- `transcribe.py`: faster-whisper `base.en`, int8, CPU, 240 s chunks cut at the quietest spot,
  word timestamps.
- `align.py`: splits the script into paragraphs → sentences, matches script words to whisper
  words with `difflib.SequenceMatcher(autojunk=False)`, gives each sentence a start/end and a
  coverage score; uncovered sentences are interpolated. It prints sentences with coverage < 0.6
  — check those by ear. Names whisper mishears ("Convair", "Solheim") are fine because the script
  text, not whisper's text, is kept.
- Also export `voiceover_sentence_timestamps.srt` for the client (see example).

### Step 2 — Shot plan (`shot_plan.md`)

Read the whole script and write a per-chapter plan: for every sentence, what the viewer should
see (named person → real photo; concept → diagram; history → archive photo; generic → stock
category), plus the on-screen text (titles, names, numbers). See
`examples/blade-vs-cavity/shot_plan.md`. Chapters also drive the music changes.

### Step 3 — Source licensed assets

**Stock video — Pexels.**
- Search pages were read in the browser (the built-in browser pane, same origin as Pexels) and
  the IDs written to `pexels_list*.txt` as `<category> <id>` lines.
- Do **not** call Pexels' internal JSON API: it was blocked as scraping. Use the public search
  page, or the official API with the client's own key.
- Download with `bash scripts/dl2.sh "$DOC_ROOT"`: 4 parallel curl jobs hit
  `https://www.pexels.com/download/video/<id>/` (the largest file) and append durations to
  `render/durations.txt`.
- After downloading:
  - **Integrity check**: `ffmpeg -v error -sseof -1.5 -i clip.mp4 -f null -` must be silent.
    Four aerial clips arrived truncated and had to be re-fetched.
  - **Dimensions**: write `render/dims.txt` with ffprobe. Anything portrait or narrower than
    1280 px is unusable.
  - **Contact sheets**: `python -I scripts/clipsheet.py` makes a frame grid per clip; look at
    every sheet. Wrong sport, watermarks, faces of identifiable non-golfers, bad framing →
    add the key to `render/exclude.txt`.
- About 450 clip IDs were downloaded for one 29-minute film; 225 were used. Get more than you think.

**Photos — Wikimedia Commons** (`scripts/wiki2.py <out_dir> <spec.json>`)
- The spec maps each key to a list of search queries and a wanted count, e.g.
  `{"mcilroy": [["Rory McIlroy"], 3]}`.
- Uses `api.wikimedia.org` title search, then `en.wikipedia.org/w/api.php imageinfo` for the
  licence, author and a 3840 px thumbnail. `commons.wikimedia.org` itself was blocked from this
  machine.
- Filters:
  - Licence must be CC BY / CC0 / PD.
  - Minimum size 1400x900.
  - A `BAD` regex drops logos, maps, statues, wax figures, posters and similar files.
- Writes `photos/manifest.json` with licence, artist, description and source URL. That file
  feeds `credits.md`.
- Open each photo and confirm it shows who the script says. If no licensed photo exists, write
  that down. In this film there were none for Karsten Solheim, Ping Anser/Eye 2, Justin Rose,
  Gotterup, Matt Fitzpatrick, Bubba Watson, McCarron, Cauley, Beman, or Pebble Beach. Those beats
  used a blurred background plus an info box instead.

**Music — Kevin MacLeod / Incompetech (CC BY 4.0).**
- Pick calm, documentary tracks, one per chapter, and save them as `music/<Title>.mp3`.
- Tracks used in this film:
  - Sincerely
  - Beauty Flow
  - Half Mystery
  - Rising Tide
  - Stay the Course
  - Late Night Radio
  - Wholesome
- Credit line: `"<Title>" Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License`.

**Do not use paid generators.** vidIQ credits were 0. AI-generated images of real golfers are
also not allowed, because they would break the "actual golfer" rule.

### Step 4 — Build the edit list (`edl_build.py`)

Copy `examples/blade-vs-cavity/edl_build.py` and replace its shot list with the new video's. Run it:

```bash
python -I edl_build.py audio/aligned.json render/edl.json
```

How the shot list is written:
- `SH(anchor, src, *overlays, **opts)` declares one shot that runs until the next shot's anchor.
- **Anchors:**
  - `int k`: the start of sentence k.
  - `(k, "word")`: the moment that word is spoken in sentence k. Use it to cut exactly on a name.
  - `float`: an absolute time in seconds.
- **Sources:**
  - `v:<cat_id>[@ss]`: a stock clip, optionally starting at `ss` seconds.
  - `p:<photo key>`: a photo.
  - `d:<diagram>`: a diagram.
  - `a|b|c`: the first one that exists and isn't excluded.
  - `auto:<category>`: the next unused clip from that category's pool. It falls back through the
    `NEAR` and `GROUP` category maps.
- **Overlay helpers**, each anchored like a shot:

  | Helper | What it adds |
  |---|---|
  | `LL` | Lower-left name or caption |
  | `LLP` | Person label; turns into a box when no photo of the person exists |
  | `box` | Key-fact panel |
  | `dimtitle` | Dimmed centred title |
  | `LOC` | Location tag |
  | `CNT` | Animated counter |
  | `BARS` | Animated bar chart |
  | `CHECK` | Checklist that builds item by item |
  | `track` | Gold ball-flight line |
- **Shot options:**
  - `trans="dissolve"`
  - `blur=True` (background for info boxes)
  - `dim=0.25`
  - `focus=(fx, fy)` for the crop centre
  - `hflip`
  - `speed`
  - `push=True` (slow push-in for static diagrams)
- **Automatic rules:**
  - No key is used twice. The builder prints `WARN` for every fallback or interpolation.
  - Stills over 7 s are split.
  - Remainders shorter than 2.5 s get merged.
  - Video clips shorter than the shot are slowed, but never below 0.4×.
- The `END` constant (VO length in seconds) is hard-coded. Set it for each video.

Manual fixes after review can be made directly in `render/edl.json`. In this film, title cards,
captions, info boxes and clip swaps were edited by shot id. Changing a shot changes its hash, so
only that segment re-renders.

### Step 5 — Graphics (`gfx.py`, `diagrams.py`)

- `gfx.py` draws every overlay as a full-frame 3840x2160 RGBA PNG, or as frames for animated
  elements.
  - Colours: GOLD `(232,182,48)`, WHITE, dark greens.
  - Montserrat ExtraBold/Bold.
  - Easing: easeInOutCubic.
- `diagrams.py` holds the animated gold-on-green technical diagrams, registered in the `DIAGRAMS`
  dict:
  - Iron head outlines; heel/toe; blade mass; strike twist; Ping 69; blade vs cavity; split set
  - Grooves and groove spacing; launch, descent and dispersion lines; strike patterns
  - The legal timeline; 7-iron and PW loft charts
- To add a diagram for a new topic, write `def name(d, t)`, where `t` runs 0→1 as the animation
  progresses, and add it to `DIAGRAMS`.
- Preview a frame with `python -I -c "import diagrams; diagrams.render('name')"`.

### Step 6 — Render segments (`render.py`, `drive.py`)

```bash
python -I scripts/drive.py render/edl.json 1      # 1 worker!
```

- `render.py` renders one shot to `render/segments/<sha1 of shot json minus id, 14 hex>.mp4`.
  - The base layer is either a scaled and cropped video, a photo with a slow Ken Burns move, or a
    diagram.
  - Overlay layers fade in at their `at` time and out at `until`.
  - The grade is applied, then the shot is encoded with libx264 `-preset faster -crf 18`, High
    profile, GOP 60, BT.709 tags.
  - Output goes to a `.tmp.mp4` first. The frame count must equal `round(dur*30)` before
    `os.replace`; otherwise it prints `ERROR` and keeps nothing.
- `drive.py` renders only the segments that are missing, so it is safe to kill and resume.
  Dissolve shots are always re-rendered last, because they need the neighbouring segment.
- **Use one worker.** On this PC three parallel workers took about 650 s per shot because of CPU
  contention. One worker took 25–45 s per shot, so 279 shots finished in about 3 hours.
- Run it in the background and log to a file. Grep the log for `ERROR`.

### Step 7 — Music mix (`mix.py`)

```bash
python -I scripts/mix.py vo.mp3 audio/mix.wav [plan.json]
```

- `plan.json` is `[[track, start_s, end_s, offset_into_track_s], …]`, one entry per chapter, with
  about 3 s overlap. Without it, the built-in plan from the example film is used.
- Each track is measured with `ebur128` and gained to **−31 LUFS**.
- Fades: 1.5 s in on the first track, 3 s between tracks, 6 s out on the last.
- The music is sidechain-compressed by the VO (`threshold 0.05, ratio 3, attack 80 ms, release 900 ms`),
  summed with the untouched VO, and the master is lowered by −1.5 dB.
- Check the result:
  - Integrated loudness ≈ −10 LUFS, the VO's own level.
  - True peak ≤ +1 dBTP. The VO itself peaks there; don't limit it.
  - Listen to the chapter joins.

### Step 8 — Assemble (`assemble.py`)

```bash
python -I scripts/assemble.py "<DOC_ROOT>/<Title> - Final 4K.mp4"
```

1. Each segment is converted to MPEG-TS with `-c copy -bsf:v h264_mp4toannexb`.
2. The TS files are byte-concatenated into `all.ts` and remuxed to `video_only.mp4`. This is a
   lossless, gap-free join of identically encoded segments.
3. That file is muxed with `audio/mix.wav` as AAC 320k 48 kHz with `-shortest -movflags +faststart`.

### Step 9 — QC (do all of it before delivering)

1. **Probe:** 3840x2160, 30/1, h264 High, yuv420p, BT.709, AAC 48k stereo. Duration must match
   the VO within 1 frame. The example came out 52,414 frames for 1747.16 s.
2. **Black frames:**
   `ffmpeg -i final.mp4 -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null -` should report none.
3. **Frozen frames:** `freezedetect=n=0.003:d=4`. Any hit must be a diagram, and any diagram with
   a hit gets `push: true` and is re-rendered.
4. **Contact sheets:** `python -I scripts/qc.py a b out.jpg` grabs one frame per shot, at the
   moment the last overlay is visible. Check them for:
   - the right person on screen
   - no repeated clip
   - text that fits its box
   - no watermark
5. **Uniqueness:** count `asset` keys in `edl.json`; every one must appear exactly once.
6. **Spot-watch:** play the start, every chapter join, every dissolve, and the end.
7. **Report the mix:** in the example, about 78% of the run time was video, 12% photos and 10%
   graphics.

### Step 10 — Deliver

- `credits.md` lists:
  - every photo, with its author, licence and source URL;
  - every Pexels clip ID, as `https://www.pexels.com/video/<id>/`;
  - the music credit lines;
  - Montserrat (SIL OFL).
- Paste the credits into the YouTube description. CC BY and CC BY-SA require it.
- The final file is too big for chat or browser-extension upload (4.4 GB). Leave it on disk and
  give the path. For Google Drive, the user drags it into drive.google.com themselves.
- Hard links (`New-Item -ItemType HardLink`) give extra copies, such as `D:\1 video.mp4`, without
  using more disk space.

## 4. Lessons and fixes (don't repeat these mistakes)

- A hand-typed clip per shot gave repeats. Use the automatic fallback pools and an exclude list.
- An anchor word missing from the transcript crashed the build. Its position is now interpolated
  from the sentence text, with a `WARN`.
- Writing Python through a heredoc mangled `\u201c` escapes. Write the files with the Write tool,
  or build the strings with `chr()`.
- Splitting photos left tiny leftover shots. Pull the next anchor in, or require a remainder of
  at least 2.5 s.
- A segment was saved short after an ffmpeg error. Now the frame count is checked before the
  rename.
- Truncated downloads decoded fine at the start but failed at the end. Always run the `-sseof`
  tail check.
- When a session restarts mid-render, segments are named by content hash, so `drive.py` simply
  continues from where it stopped.
- Freeze-detect flagged the static diagrams. The 6% push-in over the shot fixed it.
- Parallel rendering was slower, not faster. Use one worker.

## 5. Stock categories used (Pexels file prefixes)

The prefix before `_<id>` is the category. `NEAR`/`GROUP` in `edl_build.py` map fallbacks.
Categories and counts in the delivered film's download lists (449 IDs): `range 72, aerial 56,
putt 40, green 36, walk 30, bag 27, bunker 25, forge 24, ballslow 22, sim 21, cast 21, tennis 18,
workshop 17, phoenix 14, sunset 10, court 10, indoor 6` (forge/cast/workshop = club making;
tennis = the racket weight analogy; court = the USGA lawsuit years; phoenix = the move to Arizona). See
`examples/blade-vs-cavity/pexels_list*.txt` for every ID and its category.

## 6. Files

| Path | Purpose |
|---|---|
| `scripts/transcribe.py` | faster-whisper word timestamps |
| `scripts/align.py` | script ↔ transcript sentence alignment |
| `scripts/wiki2.py` | licensed Commons photo search/download + manifest |
| `scripts/dl2.sh` | Pexels downloader (4 parallel) |
| `scripts/clipsheet.py`, `scripts/sheet.py` | contact sheets for reviewing clips/photos |
| `scripts/gfx.py` | titles, lower-left labels, key boxes, counters, bars, checklist, location tags |
| `scripts/diagrams.py` | animated technical diagrams |
| `scripts/render.py` | render one shot to a 4K segment |
| `scripts/drive.py` | render all missing segments, resumable |
| `scripts/mix.py` | music bed, loudness, ducking |
| `scripts/assemble.py` | lossless join + final mux |
| `scripts/qc.py` | per-shot QC contact sheet |
| `scripts/legacy/` | earlier photo sources (Openverse, Commons direct), EDL patch, encoder benchmark |
| `examples/blade-vs-cavity/` | complete data of the delivered film: `Script.txt`, `aligned.json`, `shot_plan.md`, `edl_build.py`, final `edl.json`, `exclude.txt`, `dims.txt`, `durations.txt`, `pexels_list*.txt`, `photos_manifest.json`, `wiki2_spec.json`, music list, `credits.md`, SRT |
| `assets/Montserrat.ttf` | font (SIL OFL) |
