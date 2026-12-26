"""Generate local Presenter framing metadata. No frames or identities are stored."""
import argparse
import json
from pathlib import Path


def track(path):
    import cv2
    import numpy as np
    model = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    profile = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        raise ValueError("Cannot read footage")
    samples = []
    previous = .5
    for i in range(51):
        cap.set(cv2.CAP_PROP_POS_MSEC, i * 200)
        ok, image = cap.read()
        if not ok:
            break
        h,w = image.shape[:2]
        gray = cv2.resize(cv2.cvtColor(image,cv2.COLOR_BGR2GRAY),(360,round(360*h/w)))
        found = model.detectMultiScale(gray,1.12,5,minSize=(42,42))
        if not len(found):
            found = profile.detectMultiScale(gray,1.1,5,minSize=(42,42))
        mirrored = not len(found)
        if mirrored:
            found = profile.detectMultiScale(cv2.flip(gray, 1),1.1,5,minSize=(42,42))
        if len(found):
            # Favor continuity when a second person enters the frame.
            def center(box):
                cx = (float(box[0])+box[2]*.5)/360
                return 1-cx if mirrored else cx
            best = max(found,key=lambda b:b[2]/(1+3*abs(center(b)-previous)))
            previous = center(best)
        samples.append((previous,bool(len(found))))
    cap.release()
    if not samples:
        raise ValueError("No frames decoded")
    xs = np.array([v for v,_ in samples])
    hits = np.flatnonzero([seen for _,seen in samples])
    # Bridge brief occlusions only. Never pan across a long loss or a large cut.
    for left,right in zip(hits,hits[1:]):
        if 1 < right-left <= 5 and abs(xs[right]-xs[left]) < .25:
            u = np.arange(1,right-left)/(right-left)
            xs[left+1:right] = xs[left]+(xs[right]-xs[left])*u*u*(3-2*u)
    xs = np.pad(xs,2,mode="edge")
    return [round(float(np.median(xs[i:i+5]))*100,2) for i in range(len(samples))],sum(b for _,b in samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    centers,hits = track(args.video)
    args.output.write_text(json.dumps(dict(file=args.video.name,title="IN FOCUS",
        caption="PRESENTER STUDY",centers=centers)),encoding="utf8")
    print(f"Face detections {hits}/{len(centers)}. Inspect the crop before publishing.")
