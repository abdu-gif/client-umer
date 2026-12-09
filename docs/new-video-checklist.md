# New video checklist (client Umer)

## Inputs

- [ ] Voiceover MP3 copied into the project. It is never edited.
- [ ] Script text saved as `Script.txt`.
- [ ] Style reference noted.
- [ ] `DOC_ROOT` set, and the folders created: `audio`, `render`, `stock_pexels`, `photos`, `music`.

## Timing

- [ ] Transcribed and aligned. Every sentence with coverage below 0.6 checked by ear.
- [ ] VO length measured; `END` updated in `edl_build.py` and in `mix.py` (or in `plan.json`).
- [ ] Sentence-timestamp SRT exported.

## Shot plan and assets

- [ ] `shot_plan.md` written, chapter by chapter.
- [ ] Every named person listed, with a licensed photo found or marked "box only".
- [ ] Pexels IDs collected by category and downloaded.
- [ ] Every clip passes the tail decode check.
- [ ] `dims.txt` and `durations.txt` written.
- [ ] Contact sheets reviewed and `exclude.txt` updated.
- [ ] Commons photos downloaded, `manifest.json` complete, and each face verified.
- [ ] Music picked, one track per chapter. Kevin MacLeod CC BY 4.0 only.

## Edit

- [ ] `edl_build.py` shot list written. Zero unexpected `WARN` lines.
- [ ] No stills longer than 7 s. No repeated keys. No vertical clips.
- [ ] Diagrams longer than 7 s have `push: true`.

## Render

- [ ] `drive.py` run with 1 worker, ending in `ALLDONE`.
- [ ] No `ERROR` lines in the log.

## Audio

- [ ] `mix.py` run.
- [ ] Integrated loudness about −10 LUFS; VO untouched.
- [ ] Chapter music joins listened to.

## Assemble and QC

- [ ] `assemble.py` run.
- [ ] ffprobe: 3840x2160, 30 fps, H.264 High, AAC 48k. Duration equals the VO.
- [ ] `blackdetect` finds nothing.
- [ ] `freezedetect` hits are only push-in diagrams.
- [ ] QC contact sheets reviewed: right faces, text fits, no watermarks.
- [ ] Start, chapter joins, dissolves and end watched.

## Deliver

- [ ] `credits.md` complete: photos, Pexels IDs, music, font.
- [ ] Final file path given to the client.
