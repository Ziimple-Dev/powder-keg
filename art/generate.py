"""Generates the paint-splat art in this folder. Run: python3 art/generate.py art"""
import math, random, sys

BLUE, PINK = '#6f9cf0', '#ff4fa8'

def smooth(pts):
    n = len(pts); d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1)%n], pts[(i+2)%n]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6); c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + "Z"

def splat_shape(cx, cy, r, seed, arms=11, n=120):
    """A paint splat: a wobbly body with rounded 'arms' thrown outwards."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    arm = [(rnd.uniform(0, math.tau), rnd.uniform(.25, .75), rnd.uniform(.10, .22)) for _ in range(arms)]  # angle, length, width
    pts = []
    for i in range(n):
        a = i / n * math.tau
        k = 1 + .08*math.sin(3*a+ph[0]) + .05*math.sin(7*a+ph[1]) + .03*math.sin(13*a+ph[2])
        for aa, L, w in arm:
            dlt = math.atan2(math.sin(a-aa), math.cos(a-aa))
            k += L * math.exp(-(dlt/w)**2)
        pts.append((cx + r*k*math.cos(a), cy + r*k*math.sin(a)))
    return smooth(pts)

def splat(cx, cy, r, seed, color, op=1, drips=0):
    rnd = random.Random(seed*13+5)
    out = [f'<g opacity="{op}"><path d="{splat_shape(cx, cy, r, seed)}" fill="{color}"/>']
    for _ in range(rnd.randint(10, 16)):          # spatter
        a = rnd.uniform(0, math.tau); dist = r * rnd.uniform(1.6, 2.6); rr = r * rnd.uniform(.03, .1)
        out.append(f'<circle cx="{cx+dist*math.cos(a):.1f}" cy="{cy+dist*math.sin(a):.1f}" r="{rr:.1f}" fill="{color}"/>')
    for i in range(drips):                         # drips running down from the body
        x = cx + r * (-.5 + i / max(1, drips - 1)) * rnd.uniform(.8, 1.1); w = rnd.uniform(6, 10); L = r * rnd.uniform(1.4, 2.2)
        out.append(f'<path d="M{x:.1f},{cy:.1f}h{w:.1f}v{L:.1f}a{w/2:.1f},{w/2:.1f} 0 0 1 -{w:.1f},0z" fill="{color}"/>')
        if rnd.random() < .5: out.append(f'<circle cx="{x+w/2:.1f}" cy="{cy+L+w*1.7:.1f}" r="{w*.36:.1f}" fill="{color}"/>')
    return ''.join(out) + '</g>'

def write(name, w, h, body):
    open(f'{sys.argv[1]}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>\n')

# Main card: one big blue splat off the top-right corner, a small pink one top-left, a pink scribble.
write('hero', 400, 300,
      splat(318, -4, 64, 17, BLUE, .92, drips=3) + splat(44, 20, 15, 4, PINK, .95) +
      f'<path d="M92 22l8 15 6-12 7 16 6-13 7 14" fill="none" stroke="{PINK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
# Finish screen: a single splat behind the emoji.
write('dab', 200, 200, splat(100, 96, 46, 21, BLUE, .9))
