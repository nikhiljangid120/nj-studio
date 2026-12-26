---
name: nj-cinema-cuts
description: Direct and verify NJ Studio vertical comparison films with a frame-zero hook, three visual demonstrations, optional transparent presenter footage and a timed sound score.
---

# Direct a three-way comparison

Work in examples/hello-short. Read cinema.tsx and sound.py together. Use the same subject across the three treatments so the audience can judge the edit.

1. Choose a promise the visuals can prove. Try ONE CUT for a comparison, FIND IT for a map or HEAR IT for an audio breakdown. Keep the hook under nine characters. Show it at frame zero and check it muted.
2. Keep the first cut at 108. Match the playhead crossing the center at 184 with a lock cue. Try a full-screen wipe for a topic change and a small click for a state change.
3. At 282 switch to Atlas. Draw the route from the same quadratic curve that drives the marker. Retain the schematic label unless working from verified geography. Do not infer travel times from the graphic.
4. At 456 change scale and palette. Keep the main word legible while the foreground moves. Review the edges of the letters at phone size.
5. At 602 ask one question. PICK ONE works with numbered options. For a product demo replace both the CTA and the option labels with one relevant action.
6. For a presenter, place an owned transparent clip in public/ and set foreground to its relative filename. Inspect the face against the type at 0, 30 and 90. The video is muted. Mix any narration separately. Keep all source footage local.
7. Run npm run cinema for defaults. After changing timing, move the matching action frames in sound.py. Review playback on headphones and a phone. Check the encoded output using python verify.py out/cinema.mp4 --sound. A passing loudness test cannot establish subjective sync.
