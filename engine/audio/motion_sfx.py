"""Deterministic stereo foley. Frame numbers identify action, never file onset."""
import array
import math
import random
import sys
import wave

RATE = 48000
KINDS = {"sweep": .42, "snap": .15, "press": .12, "land": .54,
         "paper": .31, "pop": .23, "lock": .32, "tick": .065}


def render(path, cues, frames, fps=60, seed=0):
    if fps <= 0 or frames <= 0:
        raise ValueError("Invalid timeline")
    size = round(frames * RATE / fps)
    bus = array.array("f", [0]) * (size*2)
    for i, (frame, kind, db, pan) in enumerate(cues):
        if not 0 <= frame < frames or not -1 <= pan <= 1:
            raise ValueError("Invalid frame or pan")
        rng = random.Random(3181 + seed + i*97 + frame)
        variant = rng.uniform(.91, 1.09)
        duration = KINDS[kind] * variant
        anchor = round(frame * RATE / fps)
        start = anchor - round(duration * RATE * .5) if kind == "sweep" else anchor
        gain = 10**(db/20)
        slow = fast = 0.
        for j in range(round(duration*RATE)):
            pos = start + j
            if pos < 0 or pos >= size:
                continue
            t = j/RATE
            u = t/duration
            raw = rng.uniform(-1, 1)
            slow += (.018 + .065*u)*(raw-slow)
            fast += (.16 + .37*u)*(raw-fast)
            air = fast-slow
            sine, exp = math.sin, math.exp
            direction = pan
            if kind == "sweep":
                # Air accelerates into the visual crossing then falls away.
                shape = sine(math.pi*u)**3
                direction *= math.tanh((u-.5)*6)
                value = (slow*2.8 + air*.8 + .23*sine(6.283*t*(98+230*u)))*shape
            elif kind == "land":
                body = sine(6.283*(54*variant*t + 2.3*(1-exp(-62*t))))
                value = (body+.24*sine(6.283*119*variant*t))*exp(-9*t)+air*exp(-76*t)
            elif kind == "paper":
                value = air*(.26+.74*sine(49*t+2*sine(t*83))**4)*exp(-8*t)
            elif kind == "pop":
                value = sine(6.283*(230*variant*t+3*(1-exp(-95*t))))*exp(-32*t)
            elif kind == "lock":
                value = .55*air*exp(-47*t)+.45*sine(6.283*1310*variant*t)*exp(-25*t)
                value += .21*sine(6.283*3219*variant*t)*exp(-41*t)
            else:
                hz = {"snap": 410, "tick": 1470, "press": 680}[kind]*variant
                value = (air + .56*sine(6.283*hz*t))*exp(-120*t)
                if kind != "tick" and t>.032:
                    value += .56*raw*exp(-144*(t-.032))
            value *= gain*min(1, j/32, (duration-t)*120, pos/32, (size-pos)/300)
            bus[2*pos] += value*math.sqrt((1-direction)/2)
            bus[2*pos+1] += value*math.sqrt((1+direction)/2)
    pcm = array.array("h", (round(30500*math.tanh(5.8*x)) for x in bus))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path),"wb") as stream:
        stream.setparams((2,2,RATE,0,"NONE",""))
        stream.writeframes(pcm.tobytes())
