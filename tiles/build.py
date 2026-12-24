"""Draws every image on the profile page.   pip install uharfbuzz && python build/build.py"""
import base64, functools, html, json, math, pathlib
import uharfbuzz as hb

HERE = pathlib.Path(__file__).parent
DATA, FONTS, OUT = HERE / "data", HERE / "fonts", HERE.parent / "assets"
# card / line / text / quiet text, matched to GitHub's own dark and light surfaces
MODE = {"dark": dict(card="#151b23", line="#2a313c", ink="#f0f6fc", soft="#9198a1"),
        "light": dict(card="#f6f8fa", line="#d9dfe5", ink="#1f2328", soft="#59636e")}
R = 18      # card radius
P = 5       # clear space around each card, so neighbours sit 10 apart

def img(n): return "data:image/webp;base64," + base64.b64encode((DATA / f"{n}.webp").read_bytes()).decode()

@functools.lru_cache(None)
def face(font, w):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(str(FONTS / f"Geist-{w}.ttf")))); return f, f.face.upem

def outline(t, font, w, size, x, y, spacing):
    """Text as shapes: GitHub shows these files as images, where web fonts can load late or not at all."""
    f, upem = face(font, w); k = size / upem
    buf = hb.Buffer(); buf.add_str(t); buf.guess_segment_properties(); hb.shape(f, buf, {"liga": False} if spacing else {})
    out, pen = [], x
    for g, p in zip(buf.glyph_infos, buf.glyph_positions):
        X, Y = pen + p.x_offset * k, y - p.y_offset * k
        f.draw_glyph_with_pen(g.codepoint, Pen(out, X, Y, k)); pen += p.x_advance * k + spacing
    return "".join(out), pen - x

class Pen:
    def __init__(s, o, x, y, k): s.o, s.x, s.y, s.k = o, x, y, k
    def pt(s, *ps): return " ".join(f"{s.x+a*s.k:.1f} {s.y-b*s.k:.1f}" for a, b in ps)
    def moveTo(s, p): s.o.append("M" + s.pt(p))
    def lineTo(s, p): s.o.append("L" + s.pt(p))
    def qCurveTo(s, *p): s.o.append("Q" + s.pt(*p))
    def curveTo(s, *p): s.o.append("C" + s.pt(*p))
    def closePath(s): s.o.append("Z")
    endPath = closePath

class Svg:
    """A card of w x h (outer size). Coordinates inside start at the card's own corner."""
    def __init__(s, w, h, title, line=None):
        s.w, s.h, s.W, s.H, s.title, s.line, s.body, s.css = w, h, w - 2 * P, h - 2 * P, title, line, [], []
    def add(s, *m): s.body += m
    def text(s, x, y, t, size, w=400, fill="#fff", cls="", track=0):
        d, _ = outline(t, "G", w, size, x, y, track); s.add(f'<path d="{d}" fill="{fill}"' + (f' class="{cls}"' if cls else "") + "/>")
    def lines(s, x, y, ls, size, lead, **k):
        for i, l in enumerate(ls): s.text(x, y + i * lead, l, size, **k)
    def image(s, n, x, y, w, h, extra=""): s.add(f'<image href="{img(n)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid {"meet" if n == "drone" else "slice"}" {extra}/>')
    def save(s, name):
        css = "".join(s.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        edge = f'<rect x=".5" y=".5" width="{s.W-1}" height="{s.H-1}" rx="{R-.5}" fill="none" stroke="{s.line}"/>' if s.line else ""
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-P} {-P} {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img"><title>{html.escape(s.title)}</title><style>{css}</style>'
               f'<defs><clipPath id="card"><rect width="{s.W}" height="{s.H}" rx="{R}"/></clipPath></defs><g clip-path="url(#card)">{"".join(s.body)}</g>{edge}</svg>')
        OUT.mkdir(exist_ok=True); (OUT / f"{name}.svg").write_text(out); print(f"{name:20}{len(out)//1024:5} KB")

def hero(mode, mobile):
    ink, soft = ("#fff", "#a8a8a8") if mode == "dark" else ("#111", "#5c5c5c")
    s = Svg(*((400, 580) if mobile else (844, 480)), "Dhanesh Shetty. AI agents, apps and autonomous drones.", "#ffffff1f" if mode == "dark" else "#0000001a")
    s.image(f"cover-{mode}" + ("-mobile" if mobile else ""), 0, 0, s.W, s.H)
    L = 26 if mobile else 44; size = 60 if mobile else 88; y = 82 if mobile else 128
    s.text(L - 4, y, "Dhanesh", size, 600, ink, track=-size * .05); s.text(L - 4, y + size * .94, "Shetty", size, 600, ink, track=-size * .05)
    # "Software that thinks. / sees. / flies. / ships." The words are his own, from his portfolio.
    fs = 20 if mobile else 25; by = y + size * .94 + (44 if mobile else 62); T = 10; step = fs * 1.5
    _, wide = outline("Software that ", "G", 400, fs, 0, 0, -.4)
    s.text(L, by, "Software that ", fs, 400, soft, track=-.4)
    s.add(f'<clipPath id="roll"><rect x="{L+wide-4:.1f}" y="{by-fs*1.05:.1f}" width="140" height="{step:.1f}"/></clipPath><g clip-path="url(#roll)"><g class="roll">')
    for i, w in enumerate(["thinks.", "sees.", "flies.", "ships.", "thinks."]): s.text(L + wide, by + i * step, w, fs, 600, ink, track=-.4)
    s.add("</g></g>")
    s.css.append(f".roll{{animation:roll {T}s cubic-bezier(.7,0,.2,1) infinite}}@keyframes roll{{" + "".join(f"{i*25}%{',' + str(i*25+19) + '%' if i < 4 else ''}{{transform:translateY({-i*step:.1f}px)}}" for i in range(5)) + "}")
    if not mobile: s.lines(L, s.H - 74, ["Co-founder of Nexa Tech. AI & Data Science student", "in Kolhapur, India. Open to internships."], 15, 23, fill=soft)
    s.save(f"hero-{mode}" + ("-mobile" if mobile else ""))

def nidar(mobile):
    """The occupancy map is the drone's own, from the dronesim repo. The route is replanned between its seven survivor positions."""
    s = Svg(*((400, 600) if mobile else (844, 440)), "NIDAR AirMouse: an autonomous search-and-rescue drone.", "#ffffff1a")
    m = json.loads((DATA / "map.json").read_text()); k = 1.0 if mobile else 1.06; HOT = "#ff6a3d"
    ox, oy = ((s.W - m["w"] * k) / 2, 24) if mobile else (s.W - m["w"] * k - 40, (s.H - m["h"] * k) / 2)
    r = m["route"]; idx = sorted(set(range(0, len(r), 7)) | set(m["hits"]) | {len(r) - 1}); p = [r[i] for i in idx]; cum = [0]
    for a, b in zip(p, p[1:]): cum.append(cum[-1] + math.dist(a, b))
    T, FLY = 36, 84; pc = [v / cum[-1] * FLY for v in cum]; hits = [pc[idx.index(h)] for h in m["hits"]]; end = f"translate({p[-1][0]}px,{p[-1][1]}px)"
    d = "M" + "L".join(f"{x} {y}" for x, y in p); box = f'x="-90" y="-60" width="{m["w"]+180}" height="{m["h"]+120}"'
    s.css += ["@keyframes go{" + "".join(f"{q:.2f}%{{transform:translate({x}px,{y}px)}}" for q, (x, y) in zip(pc, p)) + f"100%{{transform:{end}}}}}.go{{animation:go {T}s linear infinite}}",
              f".dr{{stroke-dasharray:1;animation:dr {T}s linear infinite}}@keyframes dr{{0%{{stroke-dashoffset:1}}{FLY}%,100%{{stroke-dashoffset:0}}}}",
              f".all{{animation:all {T}s linear infinite}}@keyframes all{{0%{{opacity:0}}1%,97%{{opacity:1}}100%{{opacity:0}}}}"]
    fog = "".join(f'<path class="dr" pathLength="1" d="{d}" stroke-width="{w}" opacity="{o}"/>' for w, o in ((136, .3), (108, 1)))
    s.add(f'<rect width="{s.W}" height="{s.H}" fill="#0c0c0d"/><defs><image id="w" href="{img("walls")}" width="{m["w"]}" height="{m["h"]}"/>'
          f'<mask id="fog" maskUnits="userSpaceOnUse" {box}><g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">{fog}</g></mask></defs>'
          f'<g transform="translate({ox:.1f} {oy:.1f}) scale({k})"><use href="#w" opacity=".16"/><g class="all"><g mask="url(#fog)"><use href="#w"/></g>'
          f'<path class="dr" pathLength="1" d="{d}" fill="none" stroke="#fff" stroke-width="1.3" stroke-linejoin="round" opacity=".38"/>')
    for i, ((x, y), h) in enumerate(zip(m["surv"], hits)):
        s.css.append(f".s{i}{{animation:s{i} {T}s linear infinite}}@keyframes s{i}{{0%,{h-.2:.2f}%{{opacity:0}}{h+.6:.2f}%,100%{{opacity:1}}}}")
        s.add(f'<g class="s{i}"><circle cx="{x}" cy="{y}" r="10" fill="{HOT}" opacity=".22"/><circle cx="{x}" cy="{y}" r="4" fill="{HOT}"/></g>')
    s.add(f'<g class="go" style="transform:{end}"><circle r="26" fill="#fff" opacity=".07"/><circle r="9" fill="#0c0c0d" stroke="#fff" stroke-width="1.4"/><circle r="3.4" fill="#fff"/></g></g></g>')
    L, y = (26, 442) if mobile else (44, 74)
    s.text(L, y, "NIDAR AirMouse", 26 if mobile else 34, 600, "#fff", track=-1)
    s.lines(L, y + (30 if mobile else 38), ["A search-and-rescue drone that flies itself", "through a damaged building with no GPS."], 16 if mobile else 17, 24 if mobile else 26, fill="#a3a3a6")
    if mobile: s.text(L, s.H - 28, "7 survivors found in simulation", 16, 600, "#fff")
    else:
        s.text(L - 3, s.H - 92, "7", 76, 600, "#fff", track=-3); s.lines(L + 54, s.H - 124, ["survivors found", "in simulation"], 17, 25, fill="#fff")
        s.text(L, s.H - 40, "ROS 2, Nav2, Gazebo, OpenCV", 15, fill="#a3a3a6")
    if not mobile: s.image("drone", 236, 206, 205, 125)
    s.save("nidar" + ("-mobile" if mobile else ""))

def shilp(mobile):
    s = Svg(*((400, 640) if mobile else (844, 440)), "ShilpSetu: a photo and a voice note become a craft listing.", "#ffffff1a")
    s.add(f'<rect width="{s.W}" height="{s.H}" fill="#0a120d"/>')
    if mobile:
        s.image("artisan", 0, 0, s.W, 419)
        s.add(f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="#0a120d" stop-opacity="0"/><stop offset="1" stop-color="#0a120d"/></linearGradient><rect width="{s.W}" height="420" fill="url(#f)"/>')
        L, y = 26, 470
    else:
        s.image("artisan", s.W - 401, 0, 401, s.H)
        s.add(f'<linearGradient id="f"><stop stop-color="#0a120d"/><stop offset="1" stop-color="#0a120d" stop-opacity="0"/></linearGradient><rect x="{s.W-402}" width="170" height="{s.H}" fill="url(#f)"/>')
        L, y = 44, 74
    s.text(L, y, "ShilpSetu", 26 if mobile else 34, 600, "#fff", track=-1)
    s.lines(L, y + (30 if mobile else 38), ["A photo and a voice note become a priced", "craft listing, in the artisan's own language."], 16 if mobile else 17, 24 if mobile else 26, fill="#b3bdb6")
    # the app's own marketplace card
    if mobile: s.text(L, s.H - 32, "Live, in six languages", 16, 600, "#fff")
    else:
        s.add('<clipPath id="ph"><path d="M44 196a22 22 0 0 1 22-22H264a22 22 0 0 1 22 22V440H44Z"/></clipPath><g clip-path="url(#ph)">')
        s.image("market", 44, -106, 242, 524); s.add('</g><path d="M44.5 440V196a21.5 21.5 0 0 1 21.5-21.5H264A21.5 21.5 0 0 1 285.5 196V440" fill="none" stroke="#fff" stroke-opacity=".2"/>')
    s.save("shilpsetu" + ("-mobile" if mobile else ""))

TW, TH, ART = 422, 356, 250
def tile(name, mode, title, desc, art):
    c = MODE[mode]; s = Svg(TW, TH, f"{title}: {desc}", c["line"])
    s.add(f'<rect width="{s.W}" height="{s.H}" fill="{c["card"]}"/>'); art(s, mode)
    s.text(24, ART + 42, title, 21, 600, c["ink"], track=-.5); s.text(24, ART + 69, desc, 15.5, 400, c["soft"]); s.save(f"{name}-{mode}")

def art_toka(s, mode): s.image("toka", 0, 0, s.W, ART)
def art_kisan(s, mode): s.image("kisan", 0, 0, s.W, ART)
def art_fin(s, mode):
    s.add(f'<rect width="{s.W}" height="{ART}" fill="{"#0c0c0e" if mode == "dark" else "#ececee"}"/>'
          f'<clipPath id="fc"><rect x="36" y="{(ART-154)/2}" width="340" height="154" rx="14"/></clipPath>')
    s.image(f"fin-{mode}", 36, (ART - 154) / 2, 340, 154, 'clip-path="url(#fc)"')
def art_cam(s, mode):
    s.add(f'<radialGradient id="g" cx=".5" cy=".5" r=".62"><stop stop-color="#dccfff"/><stop offset="1" stop-color="#f5f4f0"/></radialGradient><rect width="{s.W}" height="{ART}" fill="url(#g)"/>')
    T = 12.5   # the app's filters, one after another
    for i in range(5):
        a = i * 20
        if i: s.css.append(f".c{i}{{opacity:0;animation:c{i} {T}s linear infinite}}@keyframes c{i}{{0%,{a-3}%{{opacity:0}}{a}%,{97 if i==4 else a+20}%{{opacity:1}}{100 if i==4 else a+20.1}%,100%{{opacity:0}}}}")
        s.image(f"cup{i}", s.W / 2 - 104, ART / 2 - 104, 208, 208, f'class="c{i}"')

if __name__ == "__main__":
    for mob in (False, True):
        nidar(mob); shilp(mob)
    for m in MODE:
        tile("toka", m, "TO'KA", "A desktop companion that does the task for you", art_toka)
        tile("camart", m, "CamArt", "A tiny daily camera that makes stickers", art_cam)
        tile("finsync", m, "FinSync", "Checks who has really paid you", art_fin)
        tile("kisanmitra", m, "KisanMitra", "Field sensors turned into daily farm advice", art_kisan)
