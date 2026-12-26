# Cinema cuts

![Signal, Atlas and Type in motion](cinema.gif)

## Render the comparison

From this directory with Node 22, Python 3.10+, FFmpeg and ffprobe on PATH, run

```sh
npm ci
npm run check
npm run cinema
```

Open out/cinema.mp4. The 12-second vertical film uses 720 frames at 60 fps and synthesized stereo effects. The first render can download a browser. No stock footage, music, API keys or audio packs are required. Check [Remotion licensing](https://www.remotion.dev/license) for your use case.

## Choose an entry point

| File | Composition | Use |
| --- | --- | --- |
| cinema.tsx | Cinema | A frame-zero hook, moving timeline, schematic route, kinetic type and viewer vote |
| pulse.tsx | Pulse | A layered product dial with a mute demonstration |
| studio.tsx | Showreel | Six editable shots with seven transition choices |
| studio.tsx | Presenter | A framed local clip with optional face tracking |

Run `npm run desk` for the [Showreel editor](DESK.md). For Pulse run `npx remotion render pulse.tsx Pulse out/pulse.mp4 --muted`. The desk edits Showreel only.

## Change the hook

Create copy.json with `{"hook":"ONE EDIT","cta":"VOTE NOW","foreground":""}`. Use a transparent presenter clip in public/ for optional foreground layering. Set foreground to its filename. This opening uses the first 108 frames muted. Keep source media and props local.

```sh
npx remotion render cinema.tsx Cinema out/custom.mp4 --muted --props=copy.json
python sound.py out/custom.mp4 out/final.mp4 cinema
python verify.py out/final.mp4 --sound
```

For a full presenter study install opencv-python-headless, put your clip in public/host.mp4 and run `python track.py public/host.mp4 host.json` followed by `npx remotion render studio.tsx Presenter out/host.mp4 --props=host.json`. Check the crop manually. The offline tracker samples ten seconds and cannot identify speakers.

Use the [directing guide](../../skills/nj-cinema-cuts/SKILL.md) to retime the cues. The waveform and route are illustrations. The verifier checks dimensions, duration agreement, black or repeated samples, loudness and peak level. It cannot tell if a click feels early or a caption hides a face.
