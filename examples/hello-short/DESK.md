# Cut desk

Run `npm ci` and `npm run desk` here. Open `out/desk.html` in a desktop browser. Keep its JS and CSS files beside it. After building, the editor runs offline.

1. Select a scene in the sequence or timeline. Use the playhead to inspect a frame.
2. Edit the headline and caption. Recap accepts one to three digits.
3. Use Earlier or Later to move the whole shot. The transition menu applies to all cuts.
4. Speed ramp accelerates the edges of the selected animation and slows its middle. The two-second slot and transition timing stay fixed. It does not retime footage or speech.
5. Save JSON before closing. Use Open project to resume. Put the downloaded cut.json in this folder for the commands below.

```sh
npx remotion still studio.tsx Showreel out/check.png --props=cut.json --frame=168
npx remotion render studio.tsx Showreel out/cut.mp4 --props=cut.json --muted
python verify.py out/cut.mp4
```

The editor previews the 12-second Showreel only. It does not include audio tracks or footage import. The default sound.py cue sheet follows the original order. Respot effects after changing the sequence. Review title width and safe margins before publishing.
