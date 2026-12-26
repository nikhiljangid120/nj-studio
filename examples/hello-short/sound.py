"""Frame-locked sound cues for NJ Studio examples."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine.audio.motion_sfx import render

# Frame, action, relative dB, pan (direction for sweeps).
SCORES = {
    "flyeng": [
        (0,"land",-3,0),(12,"snap",-8,.12),(51,"sweep",-6,-.8),
        (78,"press",-5,.22),(105,"sweep",-7,-.8),
        (112,"paper",-7,-.35),(120,"paper",-8,0),(128,"paper",-7,.35),
        (184,"press",-5,.28),(211,"snap",-6,0),(238,"press",-5,-.4),
        (264,"land",-4,0),(318,"press",-5,.22),(344,"sweep",-8,.75),
        *[(f,"tick",-10,(f-355)/38) for f in (346,350,353,359,362,366)],
        (371,"lock",-4,0),(398,"press",-6,.3),(424,"land",-5,0),(451,"snap",-6,-.4),
        (478,"sweep",-6,-.8),*[(f,"tick",-9,(f-514)/48) for f in range(484,551,6)],
        (552,"lock",-6,0),(583,"sweep",-7,.8),(593,"paper",-6,-.2),(601,"paper",-7,.2),
        (636,"land",-4,0),(651,"lock",-7,0),(691,"press",-5,.45),(709,"sweep",-9,-.8)],

    "cinema": [
        (0,"land",-4,0),(14,"snap",-8,.18),(27,"lock",-9,-.2),
        (108,"sweep",-6,-.9),(118,"press",-6,0),(133,"tick",-8,-.5),
        (139,"tick",-9,0),(145,"tick",-10,.5),(184,"lock",-5,0),
        (235,"snap",-8,.45),(282,"sweep",-7,-.8),(293,"paper",-4,-.3),
        (310,"pop",-8,-.5),(354,"sweep",-10,.8),(412,"lock",-4,.5),
        (456,"sweep",-7,-1),(467,"land",-4,0),(482,"snap",-9,-.4),
        (528,"pop",-9,.6),(563,"tick",-8,-.4),(602,"sweep",-7,-1),
        (614,"press",-5,0),(627,"lock",-6,0),(710,"sweep",-9,.75)],
    "hundred": [
        (0,"land",-4,0),(11,"lock",-10,.15),
        (120,"sweep",-6,-.92),(132,"snap",-6,0),
        (142,"tick",-11,-.45),(148,"tick",-11,0),(154,"tick",-11,.45),
        (240,"pop",-8,0),(252,"press",-3,.35),(255,"lock",-10,.35),
        (300,"sweep",-7,-.92),(306,"paper",-4,0),
        (354,"paper",-6,-.2),(401,"sweep",-9,.8),
        (418,"pop",-8,-.55),(422,"pop",-8,.55),
        (480,"snap",-7,0),(540,"snap",-8,0),
        (564,"sweep",-6,-.92),(571,"land",-4,0),(582,"lock",-9,0)],
    "showreel": [
        (0,"land",-5,0),(9,"tick",-10,-.25),(14,"tick",-10,.25),(18,"lock",-10,0),
        (109,"sweep",-6,-.95),(120,"pop",-6,0),
        (229,"sweep",-7,-.85),(240,"snap",-6,0),(248,"pop",-8,-.5),(300,"pop",-7,.5),
        (349,"sweep",-7,-.85),(360,"press",-6,0),
        *[(f,"tick",-11,(f-396)/52) for f in (374,386,392,396,400,406,418)],
        (428,"lock",-9,.3),(469,"sweep",-8,-.9),
        (480,"paper",-4,-.4),(486,"paper",-6,0),(493,"paper",-6,.4),
        (589,"sweep",-6,-.9),(600,"land",-5,0),(619,"pop",-9,.3),
        (636,"lock",-9,0),(709,"sweep",-9,-.8)]
}


def design(path, score="showreel"):
    render(path, SCORES[score], 720)


def master(source, target, score="showreel"):
    with tempfile.TemporaryDirectory() as folder:
        wav = Path(folder) / "effects.wav"
        design(wav, score)
        filt = "loudnorm=I=-14:TP=-3.2:LRA=8"
        result = subprocess.run(["ffmpeg", "-i", str(wav), "-af", filt+":print_format=json",
                                 "-f", "null", "-"], capture_output=True, text=True, check=True)
        m = json.JSONDecoder().raw_decode(result.stderr[result.stderr.rindex("{"):])[0]
        for key in ("I", "TP", "LRA", "thresh"):
            filt += f":measured_{key}={m['input_'+key.lower()]}"
        filt += ":offset=" + m["target_offset"] + ":linear=true,volume=0dB"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", source, "-i", str(wav),
                        "-map", "0:v:0", "-map", "1:a:0", "-af", filt, "-ar", "48000",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                        target], check=True)


if __name__ == "__main__":
    master(*sys.argv[1:])
