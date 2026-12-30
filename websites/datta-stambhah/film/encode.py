"""Film frames to one H.264 file the page can decode in any direction, plus its index.
Usage: python encode.py FRAMES_DIR PACE.json OUT_NAME WIDTH CRF"""
import sys, json, base64, subprocess
src, pj, out, W, crf = sys.argv[1:]; W = int(W); H = round(W * 2 / 3 / 2) * 2; GOP = 8
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{src}/%04d.png', '-vf', f'scale={W}:{H}:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-profile:v', 'high', '-bf', '0', '-refs', '2',
    '-g', str(GOP), '-keyint_min', str(GOP), '-sc_threshold', '0', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-x264-params', 'aq-mode=3', '-movflags', '+faststart', out + '.mp4'], check=True)
pk = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_packets', '-show_entries', 'packet=pos,size,flags', '-of', 'json', out + '.mp4'], capture_output=True, check=True).stdout)['packets']
assert all(('K' in p['flags']) == (i % GOP == 0) for i, p in enumerate(pk))
b = open(out + '.mp4', 'rb').read(); i = b.index(b'avcC'); n = int.from_bytes(b[i - 4:i], 'big'); d = b[i + 4:i - 4 + n]
json.dump({'codec': 'avc1.' + d[1:4].hex(), 'desc': base64.b64encode(d).decode(), 'w': W, 'h': H, 'gop': GOP, 'bytes': len(b), 'at': [int(p['pos']) for p in pk], 'size': [int(p['size']) for p in pk], 't': json.load(open(pj))}, open(out + '.json', 'w'), separators=(',', ':'))
print(len(pk), 'frames', round(len(b) / 1e6, 1), 'MB')
