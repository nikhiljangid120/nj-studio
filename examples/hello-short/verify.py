"""Check the rendered Showreel, including its encoded sound when supplied."""
import json
import re
import subprocess
import sys


def verify(path, sound, frames=720):
    data = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path]))
    streams = {s['codec_type']: s for s in data['streams']}
    v = streams['video']
    if (v['width'], v['height'], v['r_frame_rate'], int(v['nb_frames'])) != (1080,1920,'60/1',frames):
        raise ValueError(f'Expected {frames} frames at 1080x1920 and 60 fps')
    if sound:
        if abs(float(v['duration']) - float(streams['audio']['duration'])) > .05:
            raise ValueError('Audio and picture lengths differ by more than 50 ms')
        log = subprocess.run(['ffmpeg','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],
                             capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
        loud = float(re.search(r'I:\s*([-\d.]+) LUFS',log)[1])
        peak = float(re.search(r'Peak:\s*([-\d.]+) dBFS',log)[1])
        print(loud, 'LUFS,', peak, 'dBTP')
        if abs(loud+14) > .5 or peak > -1.5:
            raise ValueError('Outside mastering limits')
    pixels = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vf','scale=54:96:flags=area',
                                      '-pix_fmt','gray','-f','rawvideo','-'])
    stride = 54*96
    if len(pixels) != stride*frames:
        raise ValueError('Incomplete decode')
    last = None
    for i in range(frames):
        frame = pixels[i*stride:(i+1)*stride]
        if max(frame)<35 or last == frame:
            raise ValueError(f'Black or repeated frame at {i}')
        last = frame
    print(f'All {frames} frames decoded with motion.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--sound", action="store_true")
    parser.add_argument("--frames", type=int, default=720)
    args = parser.parse_args()
    verify(args.path, args.sound, args.frames)
