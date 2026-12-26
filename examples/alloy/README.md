# Alloy

A silent eight-second loop rendered directly with OpenGL 3.3. The vertex shader sweeps an elliptical cross-section along a trefoil. The fragment shader moves soft light bands across its surface. No textures, stock assets or fonts are needed.

Run from this folder with Python, an OpenGL context and FFmpeg with libx264 on PATH.

```sh
python -m pip install moderngl numpy pillow
python alloy.py preview frames.png
python alloy.py alloy.mp4
```

The MP4 is 1080 by 1920 at 60 fps. The preview samples six poses. The renderer overwrites the named output. Tested on Windows with AMD Radeon graphics.

Change zoom and roll in frame() for the camera. Change ice and fire for the studio lighting. Keep periodic angles at whole turns per eight seconds. Check frames 478, 479, 0 and 1 when changing the loop. Camera cuts are at 166 and 281.
