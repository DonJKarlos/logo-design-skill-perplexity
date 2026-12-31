#!/usr/bin/env python3
import sys, re, os, argparse
import xml.etree.ElementTree as ET

def audit(path):
    issues = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f'ERREUR XML: {e}']
    tags = [el.tag.split('}')[-1] for el in root.iter()]
    src = open(path, encoding='utf-8', errors='ignore').read()
    if not root.get('viewBox'): issues.append('WARN viewBox absent')
    if 'text' in tags: issues.append('WARN <text> vivant: convertir en paths')
    if 'image' in tags: issues.append('WARN raster embarque')
    for t in ('filter', 'mask', 'linearGradient', 'radialGradient'):
        if t in tags: issues.append(f'WARN {t} present')
    colors = set(c.lower() for c in re.findall(r'#[0-9a-fA-F]{3,8}\b', src))
    if len(colors) > 3: issues.append(f'WARN {len(colors)} couleurs')
    nums = len(re.findall(r'-?\d+\.?\d*', ' '.join(e.get('d', '') for e in root.iter() if e.get('d'))))
    issues.append(f'INFO {nums//2} points approx., {len(colors)} couleur(s)')
    return issues

def render(path, outdir, size):
    try:
        import cairosvg
    except ImportError:
        return 'cairosvg indisponible: rendu PNG impossible'
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + '.png')
    cairosvg.svg2png(url=path, write_to=out, output_width=size)
    return out

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('files', nargs='+')
    p.add_argument('--png')
    p.add_argument('--size', type=int, default=512)
    a = p.parse_args()
    for f in a.files:
        print('==', f)
        for i in audit(f): print(' ', i)
        if a.png and not any(i.startswith('ERREUR') for i in audit(f)):
            try:
                print('  PNG:', render(f, a.png, a.size))
            except Exception as e:
                print('  PNG ERREUR:', e)
