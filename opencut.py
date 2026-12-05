"""Small, offline tools for video editors (Python 3.10+)."""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

STAMP = re.compile(r'^(\d{2,}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2,}:\d{2}:\d{2},\d{3})(?:\s+.*)?$')

def seconds(stamp):
    h, m, s = stamp.replace(',', '.').split(':')
    return int(h)*3600 + int(m)*60 + float(s)

def parse_srt(text):
    cues = []
    for block in re.split(r'\n\s*\n', text.replace('\r\n','\n').strip()):
        if not block.strip():
            continue
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines.pop(0)
        match = STAMP.fullmatch(lines[0].strip()) if lines else None
        if not match or len(lines) < 2:
            raise ValueError(f'Invalid subtitle block: {block[:80]}')
        start, end = match.groups()
        if seconds(end) <= seconds(start):
            raise ValueError(f'Invalid cue duration: {start} --> {end}')
        cues.append((start, end, '\n'.join(line.strip() for line in lines[1:])))
    return cues

def clean_srt(cues):
    return '\n\n'.join(f'{i}\n{s} --> {e}\n{t}' for i,(s,e,t) in enumerate(cues,1)) + ('\n' if cues else '')

def write_markers(cues, destination):
    with open(destination,'w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['start_seconds','end_seconds','caption'])
        for s,e,t in cues:
            writer.writerow([f'{seconds(s):.3f}',f'{seconds(e):.3f}',t.replace('\n',' ')])

def detect_scenes(source, destination, threshold):
    if not 0 < threshold < 1:
        raise ValueError('Threshold must be between 0 and 1.')
    result=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',str(source),'-an','-vf',f"select=gt(scene\\,{threshold}),showinfo",'-f','null','-'],capture_output=True,text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-1500:])
    times=[float(v) for v in re.findall(r'pts_time:([0-9.]+)',result.stderr)]
    with open(destination,'w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f); writer.writerow(['scene_change_seconds'])
        writer.writerows([[f'{t:.3f}'] for t in times])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ['clean-srt','caption-markers','scenes']:
        p=sub.add_parser(name); p.add_argument('source',type=Path); p.add_argument('output',type=Path)
        if name=='scenes': p.add_argument('--threshold',type=float,default=.35)
    a=parser.parse_args()
    try:
        if a.source.resolve()==a.output.resolve(): raise ValueError('Choose a different output file to preserve the original.')
        if a.output.exists(): raise ValueError('Output already exists; choose a new filename.')
        if a.command=='scenes': detect_scenes(a.source,a.output,a.threshold)
        else:
            cues=parse_srt(a.source.read_text(encoding='utf-8-sig'))
            if a.command=='clean-srt': a.output.write_text(clean_srt(cues),encoding='utf-8')
            else: write_markers(cues,a.output)
        print(f'Created {a.output}')
    except (ValueError,OSError,RuntimeError) as exc:
        parser.exit(1,f'Error: {exc}\n')

if __name__=='__main__': main()
