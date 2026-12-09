# client-umer

The complete, reusable pipeline used to produce client **Umar Khan**'s 4K golf documentary
*"Blade vs Cavity Back Golf Irons"*: a 29-minute voiceover turned into a 3840x2160 30 fps
documentary with 279 sentence-synced shots, licensed stock and photos, animated graphics, and
a ducked music bed.

- **Workflow / skill:** [`SKILL.md`](SKILL.md). Start here. It covers every step, every
  setting and every mistake to avoid.
- **Scripts:** [`scripts/`](scripts). These are the actual tools that rendered the film.
- **Full example project data:** [`examples/blade-vs-cavity/`](examples/blade-vs-cavity).
- **Per-video checklist:** [`docs/new-video-checklist.md`](docs/new-video-checklist.md).

## Use as a Claude Code skill

```powershell
git clone https://github.com/<you>/client-umer "$env:USERPROFILE\.claude\skills\client-umer"
```

Then say *"use the client-umer skill: new voiceover is X, script is Y"*.

## Quick run

Run these in Git Bash, with `DOC_ROOT` set to the project folder:

```bash
export DOC_ROOT="/d/Golf Documentary Toolkit/New Video"
ffmpeg -i "$DOC_ROOT/vo.mp3" -ac 1 -ar 16000 "$DOC_ROOT/audio/vo16k.wav"
python -I scripts/transcribe.py "$DOC_ROOT/audio/vo16k.wav" "$DOC_ROOT/audio/transcript.json"
python -I scripts/align.py "$DOC_ROOT/audio/transcript.json" "$DOC_ROOT/Script.txt" "$DOC_ROOT/audio/aligned.json"
bash scripts/dl2.sh "$DOC_ROOT"
python -I scripts/wiki2.py "$DOC_ROOT/photos" spec.json
python -I edl_build.py "$DOC_ROOT/audio/aligned.json" "$DOC_ROOT/render/edl.json"   # your copy, edited for the new script
python -I scripts/drive.py "$DOC_ROOT/render/edl.json" 1
python -I scripts/mix.py "$DOC_ROOT/vo.mp3" "$DOC_ROOT/audio/mix.wav" plan.json
python -I scripts/assemble.py "$DOC_ROOT/Final 4K.mp4"
```

The `dl2.sh` step downloads the stock clips; the `wiki2.py` step downloads the photos.

## Not in the repo

Media files are left out because of their size and licensing: the voiceover, stock clips,
photos, music, rendered segments and the final MP4. The lists needed to download them again are
in `examples/` (Pexels IDs, photo manifest, music titles).

## Licences of third-party material

- Montserrat font: SIL Open Font License.
- Downloaded assets keep their own licences (Pexels License, CC BY / CC BY-SA / CC0 / PD, Kevin
  MacLeod CC BY 4.0). See `examples/blade-vs-cavity/credits.md`.
