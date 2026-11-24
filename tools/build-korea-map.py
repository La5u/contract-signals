#!/usr/bin/env python3
"""Province and district maps of South Korea for the Korean contract picker, from KOSTAT 2018 boundaries
(github.com/southkorea/southkorea-maps: kostat/2018/json/skorea-provinces-2018-geo.json and
skorea-municipalities-2018-topo.json), projected, simplified and renamed to the names the buyer data uses
(강원특별자치도 2023, 전북특별자치도 2024, 광주광역시 + 전라남도 = 전남광주통합특별시 2026, 군위군 to 대구 2023; the
구 of cities such as 수원시 merged into the city, as buyers.json lists cities).
Outputs: assets/korea-provinces.json {viewBox, regions: [{name, en, short, d, x, y[, ax, ay][, islands]}]} and
assets/korea-districts.json {<province>: {viewBox, cities: [{name, en, d, x, y}], wards?: {<city>: {viewBox, cities}}}}. Label points are the interior point
farthest from the edges (holes, e.g. Seoul in Gyeonggi, need fill-rule evenodd).

Usage: python3 -I tools/build-korea-map.py <provinces-geo.json> <municipalities-topo.json>
"""
import argparse
import re
import json
import math
from pathlib import Path

# 2018 name -> (current name used by buyers.json, English, short Korean label)
NAMES = {
    '서울특별시': ('서울특별시', 'Seoul', '서울'), '부산광역시': ('부산광역시', 'Busan', '부산'),
    '대구광역시': ('대구광역시', 'Daegu', '대구'), '인천광역시': ('인천광역시', 'Incheon', '인천'),
    '광주광역시': ('전남광주통합특별시', 'Jeonnam-Gwangju', '전남광주'), '대전광역시': ('대전광역시', 'Daejeon', '대전'),
    '울산광역시': ('울산광역시', 'Ulsan', '울산'), '세종특별자치시': ('세종특별자치시', 'Sejong', '세종'),
    '경기도': ('경기도', 'Gyeonggi', '경기'), '강원도': ('강원특별자치도', 'Gangwon', '강원'),
    '충청북도': ('충청북도', 'Chungbuk', '충북'), '충청남도': ('충청남도', 'Chungnam', '충남'),
    '전라북도': ('전북특별자치도', 'Jeonbuk', '전북'), '전라남도': ('전남광주통합특별시', 'Jeonnam-Gwangju', '전남광주'),
    '경상북도': ('경상북도', 'Gyeongbuk', '경북'), '경상남도': ('경상남도', 'Gyeongnam', '경남'),
    '제주특별자치도': ('제주특별자치도', 'Jeju', '제주'),
}
WIDTH = 600          # SVG units across the province map; district maps fit 600 x 600
TOLERANCE = 0.6      # Douglas-Peucker tolerance in SVG units
MIN_AREA = 6.0       # islands smaller than this (SVG units squared) are dropped
LAT0 = 36.0
# Labels of small, crowded regions moved off their shape (dx, dy in SVG units) with a leader line to the shape.
OFFSETS = {'서울특별시': (6, -24), '인천광역시': (-34, 24), '세종특별자치시': (-14, -24), '대전광역시': (40, 14),
           '충청남도': (-8, 26)}


def project(lon, lat):
    return lon * math.cos(math.radians(LAT0)), -lat


def simplify(points, tol):
    if len(points) < 4:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = points[a], points[b]
        dx, dy = x2 - x1, y2 - y1
        norm = math.hypot(dx, dy) or 1e-12
        best, idx = 0.0, None
        for i in range(a + 1, b):
            x, y = points[i]
            d = abs(dy * (x - x1) - dx * (y - y1)) / norm if (dx or dy) else math.hypot(x - x1, y - y1)
            if d > best:
                best, idx = d, i
        if idx is not None and best > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(points, keep) if k]


def area(ring):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]))) / 2


def inside(x, y, ring):
    c = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def edge_distance(x, y, ring):
    best = float('inf')
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
        best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return best


def label_point(ring, holes=(), steps=40):
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    best = (-1, sum(xs) / len(xs), sum(ys) / len(ys))
    for i in range(steps + 1):
        for j in range(steps + 1):
            x = min(xs) + (max(xs) - min(xs)) * i / steps
            y = min(ys) + (max(ys) - min(ys)) * j / steps
            if inside(x, y, ring) and not any(inside(x, y, h) for h in holes):
                d = min([edge_distance(x, y, ring)] + [edge_distance(x, y, h) for h in holes])
                if d > best[0]:
                    best = (d, x, y)
    return best[1], best[2]


# KOSTAT 2018 municipality code prefix -> current province name
CODES = {'11': '서울특별시', '21': '부산광역시', '22': '대구광역시', '23': '인천광역시', '24': '전남광주통합특별시',
         '25': '대전광역시', '26': '울산광역시', '29': '세종특별자치시', '31': '경기도', '32': '강원특별자치도',
         '33': '충청북도', '34': '충청남도', '35': '전북특별자치도', '36': '전남광주통합특별시', '37': '경상북도',
         '38': '경상남도', '39': '제주특별자치도'}


def path_d(shapes):
    return ''.join('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in s[:-1]) + 'Z' for s in shapes)


def draw(rings, fit, keep=lambda ring: False):
    """rings: {name: [(lon/lat ring, is_hole)]} -> (shapes, labels, w, h) scaled so the bounding box fits `fit`."""
    proj = {n: [([project(lon, lat) for lon, lat in r], hole) for r, hole in rs] for n, rs in rings.items()}
    xs = [x for rs in proj.values() for r, _ in rs for x, _ in r]
    ys = [y for rs in proj.values() for r, _ in rs for _, y in r]
    scale = min(fit[0] / (max(xs) - min(xs)), fit[1] / (max(ys) - min(ys)))
    x0, y0 = min(xs), min(ys)
    out = {}
    for name, rs in proj.items():
        shapes, outer, holes, tiny = [], [], [], []
        for r, hole in rs:
            pts = [((x - x0) * scale, (y - y0) * scale) for x, y in r]
            if area(pts) < MIN_AREA:
                if keep(r) and not hole:
                    tiny.append(pts)
                continue
            pts = simplify(pts, TOLERANCE)
            if len(pts) >= 4:
                shapes.append(pts)
                (holes if hole else outer).append(pts)
        lx, ly = label_point(max(outer, key=area), holes)
        out[name] = (shapes + tiny, round(lx, 1), round(ly, 1), tiny)
    return out, (max(xs) - x0) * scale, (max(ys) - y0) * scale


def topo_rings(topo):
    """Decode a quantized TopoJSON object into {properties: [(ring, is_hole)]} in lon/lat."""
    (sx, sy), (tx, ty) = topo['transform']['scale'], topo['transform']['translate']
    arcs = []
    for arc in topo['arcs']:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(ids):
        pts = []
        for i in ids:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += a[1:] if pts else a
        return pts

    for g in list(topo['objects'].values())[0]['geometries']:
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
        yield g['properties'], [(ring(r), k > 0) for poly in polys for k, r in enumerate(poly)]


def city_of(name):
    """구 of a city with districts (수원시장안구, 고양시 덕양구) -> the city; 구 of a metropolitan city stays."""
    m = re.match(r'^(\S+?시)\s?\S+구$', name)
    return m[1] if m else name


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('provinces', type=Path)
    ap.add_argument('municipalities', type=Path)
    ap.add_argument('--out', type=Path, default=Path(__file__).resolve().parent.parent / 'assets')
    a = ap.parse_args()
    rings = {}
    for f in json.loads(a.provinces.read_text(encoding='utf-8'))['features']:
        name = f['properties']['name']
        if name not in NAMES:
            raise SystemExit(f'unknown province {name!r}')
        if name == '광주광역시':  # merged into 전남광주통합특별시: inside 전라남도's outline, whose hole it filled
            continue
        geom = f['geometry']
        polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        for poly in polys:
            for k, r in enumerate(poly if name != '전라남도' else poly[:1]):
                rings.setdefault(NAMES[name][0], []).append((r, k > 0))
    dokdo = lambda r: min(lon for lon, _ in r) > 131.8  # under a pixel: kept as a dot with a label
    drawn, w, h = draw(rings, (WIDTH, 10 ** 6), dokdo)
    info = {v[0]: v for v in NAMES.values()}
    regions = []
    for name, (shapes, lx, ly, tiny) in drawn.items():
        _, en, short = info[name]
        region = {'name': name, 'en': en, 'short': short, 'd': path_d(shapes), 'x': lx, 'y': ly}
        if name in OFFSETS:
            dx, dy = OFFSETS[name]
            region.update(x=round(lx + dx, 1), y=round(ly + dy, 1))
            if name != '충청남도':  # plain move, no leader
                region.update(ax=lx, ay=ly)
        if tiny:
            pts = [p for s in tiny for p in s]
            region['islands'] = [{'en': 'Dokdo', 'short': '독도', 'cx': round(sum(x for x, _ in pts) / len(pts), 1),
                                  'cy': round(sum(y for _, y in pts) / len(pts), 1)}]
        regions.append(region)
    provinces = {'source': 'KOSTAT 2018 provinces via github.com/southkorea/southkorea-maps, renamed to 2026 provinces',
                 'viewBox': f'0 0 {WIDTH} {h:.0f}', 'regions': sorted(regions, key=lambda r: r['name'])}
    # Districts: cities/counties/districts per province, as the buyer picker names them.
    by_province = {}
    for props, rs in topo_rings(json.loads(a.municipalities.read_text(encoding='utf-8'))):
        province = '대구광역시' if props['name'] == '군위군' else CODES[props['code'][:2]]
        city = city_of(props['name'])
        # English: 'Gapyeong-gun' -> 'Gapyeong'; a city's 구 ('Suwonsijangangu') -> the part before 'si' ('Suwon')
        en = (re.sub(r'-?(si|gun)$' if props['name'][-1] in '시군' else r'$^', '', props['name_eng']) if city == props['name']
              else {'포항시': 'Pohang', '창원시': 'Changwon'}.get(city) or re.match(r'^(.+?)si', props['name_eng'])[1])
        entry = by_province.setdefault(province, {}).setdefault(city, {'rings': [], 'en': None})
        entry['rings'] += rs
        entry['en'] = entry['en'] or en
        if city != props['name']:  # a ward (구) of a city: kept for the city's own map
            ward_en = re.sub(r'(?i)^' + re.escape(en) + 'si', '', props['name_eng'])
            ward_en = re.sub(r'-?gu$', '', ward_en)
            entry.setdefault('wards', {})[props['name'][len(city):].strip()] = (rs, ward_en[:1].upper() + ward_en[1:])
    districts = {}
    for province, cities in by_province.items():
        if len(cities) < 2:
            continue
        drawn, w2, h2 = draw({c: v['rings'] for c, v in cities.items()}, (WIDTH, WIDTH))
        districts[province] = {'viewBox': f'0 0 {w2:.0f} {h2:.0f}', 'cities': sorted(
            ({'name': c, 'en': cities[c]['en'] or c, 'd': path_d(shapes), 'x': lx, 'y': ly}
             for c, (shapes, lx, ly, _) in drawn.items()), key=lambda c: c['name'])}
        for city, v in cities.items():
            if len(v.get('wards', {})) < 2:
                continue
            drawn, w3, h3 = draw({wd: r for wd, (r, _) in v['wards'].items()}, (WIDTH, WIDTH))
            districts[province].setdefault('wards', {})[city] = {'viewBox': f'0 0 {w3:.0f} {h3:.0f}', 'cities': sorted(
                ({'name': wd, 'en': v['wards'][wd][1], 'd': path_d(shapes), 'x': lx, 'y': ly}
                 for wd, (shapes, lx, ly, _) in drawn.items()), key=lambda c: c['name'])}
    for fname, data in (('korea-provinces.json', provinces), ('korea-districts.json', districts)):
        out = a.out / fname
        out.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        print(f'-> {out} ({out.stat().st_size / 1024:.0f} KiB)')


if __name__ == '__main__':
    main()
