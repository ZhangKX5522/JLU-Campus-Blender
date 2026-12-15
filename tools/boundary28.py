"""Compare the 2.8 flight envelope with the built-in shot; optionally draw it in Blender."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'assets/boundary28.json'
COLLECTION = '2.8 · 校界与无人机航线'


def game_config(game):
    """Trace the same walls, connecting the openings at gates and old railings."""
    survey = runpy.run_path(str(game / 'tools/perimeter27.py'))
    walls = survey['WALLS']
    ring = [p for line in walls[:6] for p in line]
    # South end of the original Qianjin Street railing in source/landscape.py.
    ring.append(survey['east'](364, -211))
    ring.extend(p for line in walls[:5:-1] for p in line[::-1])
    expected = [[round(x, 3), round(y, 3)] for x, y in ring]
    code = (game / 'game/world/campus_boundary.gd').read_text(encoding='utf-8')
    section = code.split('const OUTLINE := [', 1)[1].split(']', 1)[0]
    actual = [[float(x), float(y)] for x, y in re.findall(r'Vector2\(([-.\d]+),\s*([-.\d]+)\)', section)]
    if actual != expected:
        raise ValueError('Game outline differs from the railing and gate survey')
    radii = {k.lower(): float(v) for k, v in re.findall(r'const (BEGIN|FAR) := ([\d.]+)', code)}
    if not 0 < radii['begin'] < radii['far']:
        raise ValueError('Invalid flight envelope')
    return dict(outline=actual, **radii)


def bake(config):
    from shapely import Polygon

    polygon = Polygon(config['outline'])
    if not polygon.is_valid:
        raise ValueError('Invalid campus polygon')
    data = dict(config)
    for key in ('begin', 'far'):
        edge = polygon.buffer(config[key], quad_segs=24)
        data[key+'_line'] = [[round(x, 3), round(y, 3)] for x, y in edge.exterior.coords[:-1]]
    ASSET.write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8')


def signed_distance(x, y, ring):
    """Positive outside. Project onto finite segments, including the closing edge."""
    best = math.inf
    inside = False
    ax, ay = ring[-1]
    for bx, by in ring:
        dx, dy = bx - ax, by - ay
        t = min(1., max(0., ((x-ax)*dx + (y-ay)*dy) / (dx*dx + dy*dy)))
        best = min(best, math.hypot(x-ax-t*dx, y-ay-t*dy))
        if (ay > y) != (by > y) and x < ax + dx * (y-ay) / dy:
            inside = not inside
        ax, ay = bx, by
    return -best if inside else best


def check(data):
    ring = data['outline']
    for name in ('begin', 'far'):
        radius = data[name]
        points = data[name+'_line']
        # Check both joints and chord midpoints of the viewport approximation.
        for i, (x, y) in enumerate(points):
            a, b = points[i-1]
            error = abs(signed_distance(x, y, ring) - radius)
            sag = abs(signed_distance((x+a)/2, (y+b)/2, ring) - radius)
            if max(error, sag) > .1:
                raise ValueError(f'{name} offset out of tolerance at {(x, y)}')
    with (ROOT / 'docs/camera.csv').open(encoding='utf-8') as f:
        path = [tuple(float(row[k]) for k in 'xyz') for row in csv.DictReader(f)]
    distance = [signed_distance(x, y, ring) for x, y, z in path]
    peak = max(distance)
    print(f'{len(ring)} edges, {len(path)} frames, '
          f'{sum(d > data["begin"] for d in distance)} in the outer band; '
          f'furthest {peak:.3f} m at frame {distance.index(peak)+1}')
    if peak > data['far']:
        raise ValueError('A camera position falls beyond the outer contour')
    return path


def overlay(data, path):
    import bpy

    if bpy.data.collections.get(COLLECTION):
        raise RuntimeError('Overlay already open; reload the original project first')
    group = bpy.data.collections.new(COLLECTION)
    bpy.context.scene.collection.children.link(group)
    group.hide_render = True

    def line(title, points, color, closed=True):
        curve = bpy.data.curves.new(title, 'CURVE')
        curve.dimensions = '3D'
        spline = curve.splines.new('POLY')
        spline.points.add(len(points)-1)
        for p, xyz in zip(spline.points, points):
            p.co = (*xyz, 1.)
        spline.use_cyclic_u = closed
        obj = bpy.data.objects.new(title, curve)
        obj.hide_render = True
        obj.show_in_front = True
        obj.color = (*color, 1.)
        group.objects.link(obj)

    for key, title, color in [
        ('outline', '校界', (.1, .95, .67)),
        ('begin_line', f'导流开始 · {data["begin"]:g} m', (1., .64, .14)),
        ('far_line', f'外沿 · {data["far"]:g} m', (1., .2, .12)),
    ]:
        line(title, [(x, y, 0.) for x, y in data[key]], color)
    line('摄影机轨迹', path, (.5, .7, 1.), False)


if __name__ == '__main__':
    in_blender = 'bpy' in sys.modules
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, help='also check the game sources')
    parser.add_argument('--sync', action='store_true', help='update only assets/boundary28.json')
    cli = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    args = parser.parse_args(cli if in_blender else None)
    if args.sync and not args.game:
        parser.error('--sync requires --game')
    config = game_config(args.game) if args.game else {}
    if args.sync:
        bake(config)
    data = json.loads(ASSET.read_text(encoding='utf-8'))
    if any(data.get(k) != v for k, v in config.items()):
        raise ValueError('Model and game disagree; review the outline and run --sync')
    path = check(data)
    if in_blender:
        overlay(data, path)
