---
name: audio
description: Prepare game audio, implement Roblox sound cues and verify timing, mix, asset access and muted gameplay.
---

Inventory the intended take, rights, cue IDs, cue times, spatial origin and whether playback belongs to one player or everyone. Preserve supplied originals. Derive editable PCM masters in a new working folder. For example, inspect a source and extract a selected region with FFmpeg.

```sh
ffprobe -v error -show_format -show_streams -of json source.wav
ffmpeg -n -i source.wav -ss 1.25 -t 0.8 -ar 48000 -c:a pcm_s16le cue.wav
ffmpeg -i cue.wav -af ebur128=peak=true -f null -
```

Replace example times with measured boundaries. Audition tails, loop seams, clipping and dialogue over the loudest scene. Set group levels relative to existing cues. Cap overlapping one-shots and release temporary emitters after completion or cancellation. Bind a cue once to its triggering event.

Check cold start, rapid repetition, interruption, distance rolloff, muted captions and mobile playback. Confirm hosted asset permission and the selected recording independently of local files. Document what was actually heard, including fallback or silence. Obtain authorization before uploading.
