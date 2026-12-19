"""Our own CAD models of standard bought hardware for base/ (dowel pins, M2 ball joints, threaded rod, nuts, screws,
washers, igus bushing, shaft). First used by articulated_finger/concepts/v5_materials (v5m); general, reusable.

    python3 tools/gen_base_hardware.py            write every part's script base/<folder>/cad/<PN>_<name>.json
    python3 tools/gen_base_hardware.py --build    ... then run each (.sc + STEP/STL next to SOURCE.md), eval, and
                                                  write base/<folder>/SOURCE.md with the measured volume / bbox
    python3 tools/gen_base_hardware.py --build KEY ...   only those parts; the other parts of their folders are eval'd
                                                  (not rebuilt) for SOURCE.md
Threaded rod of any cut length: SPECS[key] = rod_spec('M2' | 'M3', L) (see rod_spec).

Each part: one SolidCraft script (metadata first, named parameters with the design intent, named features, export
steps). The STEP / STL sit next to SOURCE.md as `<PN>_<name>.step` (no revision: a bought part does not change; a
better model gets a new LIB number), so the folder is not a print-kit version folder (no exports/ subfolder).
Threads are not modelled: screws, rods and studs are plain cylinders at the nominal (major) diameter, nut / socket
bores at the drawn size given below. Every dimension says in SPECS where it comes from: V = from a standard table,
datasheet or vendor model; U = UNVERIFIED (shop listing, memory or derived).
Origin / axis conventions are per part (CONV) and copied into SOURCE.md: assemblies place the parts with them.
"""
import json
import math
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parts  # noqa: E402

CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=6G', '-p', 'MemoryHigh=5G', '-p', 'MemorySwapMax=0', '--']


def fx(v):
    return round(v, 4)


# ---------------------------------------------------------------- the parts
# key -> folder, PARTS.md name, kind, dims, sources. The PN is looked up in PARTS.md by name (tools/parts.py).
DOWEL_SRC = ("ISO 8734 (hardened dowel, m6): d 3, chamfer c ~0.5 (V, ISO 8734:1997 sample table, "
             "https://cdn.standards.iteh.ai/samples/20002/ba95529de6a64437ac7454e14dbd2ef6/ISO-8734-1997.pdf); "
             "m6 = 3.002 .. 3.008 (U, ISO 286 from memory). ISO 8734 lists d 3 only from l 8 to 30 (U, "
             "fasteners.eu table); shorter Ø3 hardened pins (3x4, 3x6) are catalogue items sold as 'DIN 6325 m6 / ISO 8734' "
             "(U, McMaster listing; Ganter DIN 6325 lists 3 x 6 .. 32, V: "
             "https://static.mercateo.com/19/e86898e06a0d4846b6196bdffa8d0062/pdf/6325.pdf). Ends modelled as 45 deg "
             "chamfers both sides (ISO 8734 has one chamfered and one crowned end: simplified, U).")
BJ_SRC = ("AmazingHand BOM 'Ball joint M2 L19' (QUARKZMAN, amazon.fr B0CWRYCCRJ; listing not readable: U). Dimensions "
          "measured on Pollen Robotics' own simulation meshes rotule_ball.stl / rotule_lever.stl in "
          "github.com/pollen-robotics/AmazingHand Demo/AHSimulation (V as Pollen's model, not a vendor drawing): socket "
          "19.0 long (ball centre to shank end 15.25, round head 3.75 beyond the centre), head Ø7.5 x 2.5 plate, shank "
          "Ø4.0 from 6.5 to 15.25, shank bore Ø1.8 to 7.0 from the centre (self-taps onto M2 rod), ball Ø5.0 with flats "
          "at +-2.07 and collars Ø2.8 to +-2.9, ball bore Ø2.0 (for the M2 x 12 screw supplied with it, per the "
          "AmazingHand assembly guide). The plate between head and shank is modelled 4.6 wide (U). The cavity is drawn "
          "Ø5.1 (0.05 per side, so a clearance check reads the ball's seat). Swing (tilt of the ball axis against the "
          "plate normal) is not published: from this geometry the socket's face edge meets a collar at 25.9 deg (U, "
          "derived; measure a real part).")
SPECS = {
    'dowel_3x4': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x4', kind='dowel', d=3.0, l=4.0, c=0.4, src=DOWEL_SRC,
                      desc='PIN, DOWEL, D3 X 4, HARDENED, M6'),
    'dowel_3x6': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x6', kind='dowel', d=3.0, l=6.0, c=0.5, src=DOWEL_SRC,
                      desc='PIN, DOWEL, D3 X 6, HARDENED, M6'),
    'dowel_3x8': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x8', kind='dowel', d=3.0, l=8.0, c=0.5, src=DOWEL_SRC,
                      desc='PIN, DOWEL, D3 X 8, HARDENED, M6, ISO 8734'),
    'dowel_3x10': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x10', kind='dowel', d=3.0, l=10.0, c=0.5, src=DOWEL_SRC,
                       desc='PIN, DOWEL, D3 X 10, HARDENED, M6, ISO 8734'),
    'dowel_3x12': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x12', kind='dowel', d=3.0, l=12.0, c=0.5, src=DOWEL_SRC,
                       desc='PIN, DOWEL, D3 X 12, HARDENED, M6, ISO 8734'),
    'dowel_3x18': dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x18', kind='dowel', d=3.0, l=18.0, c=0.5, src=DOWEL_SRC,
                       desc='PIN, DOWEL, D3 X 18, HARDENED, M6, ISO 8734'),
    'dowel_2x8': dict(folder='iso8734_dowel-pin-d2', name='dowel-pin-d2x8', kind='dowel', d=2.0, l=8.0, c=0.35,
                      src="ISO 8734 d 2 (l 5 .. 20, U: fasteners.eu table); chamfer modelled 0.35 (U).",
                      desc='PIN, DOWEL, D2 X 8, HARDENED, M6, ISO 8734'),
    'ball_joint': dict(folder='m2_ball-joint', name='ball-joint-m2-l19', kind='balljoint', shank_end=15.25, src=BJ_SRC,
                       desc='BALL JOINT, M2, L19, SOCKET + BALL (D5, D2 BORE)'),
    'ball_joint_cut': dict(folder='m2_ball-joint', name='ball-joint-m2-l19-cut12', kind='balljoint', shank_end=12.0,
                           src="ball-joint-m2-l19-cut12: the L19 joint above with its shank sawn off 12.0 from the ball centre "
                           "(5.0 of thread left), for rods too short for two full joints.",
                           desc='BALL JOINT, M2, L19, SHANK CUT TO 12 FROM BALL CENTRE'),
    'nut_m2': dict(folder='iso4032_nut-m2', name='nut-m2', kind='nut', s=4.0, m=1.6, bore=2.0,
                   src="ISO 4032 M2: s 4.00 / 3.82, m 1.60 / 1.35, e min 4.32 (V, https://www.fasteners.eu/standards/ISO/4032/); "
                       "DIN 934 M2 the same s / m (U). Bore drawn Ø2.0 (thread not modelled).",
                   desc='NUT, HEX, M2, ISO 4032 / DIN 934'),
    'screw_m2x8': dict(folder='iso7380_screw-m2', name='screw-button-m2x8', kind='screw', d=2.0, l=8.0, dk=3.5, k=1.1, hexs=1.3,
                       src="ISO 7380-1 M2 button head hex socket: dk 3.5, k 1.1, socket s 1.3 (U, from memory). Thread "
                           "not modelled (Ø2.0 shank). Head modelled as a cylinder (the dome is lower: conservative).",
                       desc='SCREW, BUTTON HEAD, HEX SOCKET, M2 X 8, ISO 7380'),
    'washer_m2': dict(folder='iso7089_washer-m2', name='washer-m2', kind='washer', d1=2.2, d2=5.0, h=0.3,
                      src="ISO 7089 M2: d1 2.2, d2 5.0, h 0.3 (U, from memory).",
                      desc='WASHER, PLAIN, M2, ISO 7089'),
    'bushing': dict(folder='igus_gfm-0608-04', name='bushing-gfm-0608-04', kind='bushing', d1=6.04, d2=8.0, d3=12.0, b1=4.0, b2=1.0,
                    src="igus iglidur flange bearing 0608-04: d1 6, d2 8, d3 12, b1 4 (overall), b2 1 (V, igus G1FM-0608-04 / "
                        "J350FM-0608-04 pages, same dimensions: https://www.igus.eu/product/14909). GFM itself only on RS "
                        "listings (U). Housing H7 (8.000 .. 8.015), shaft h9 min; d1 after press-in E10 = 6.020 .. 6.068 "
                        "(V, https://www.igus.eu/info/plain-bearings-iglidur-g-material-data). d1 drawn 6.04 (mid of E10).",
                    desc='BUSHING, FLANGED, IGLIDUR G, ID6 OD8 FL12 L4, IGUS GFM-0608-04'),
    'shaft_6x22': dict(folder='shaft_d6', name='shaft-d6x22', kind='dowel', d=6.0, l=22.0, c=0.8,
                       src="Ø6 x 22 ground steel: ISO 8734 dowel 6 x 22 (m6) or Ø6 h6 silver steel cut to length. Chamfer "
                           "modelled 0.8 (U). igus asks h9 or better for the bushing (V).",
                       desc='SHAFT, D6 X 22, STEEL, H6 / M6'),
    'pt_k25x8': dict(folder='ejot_pt-screw-k25', name='screw-pt-k25x8', kind='screw', d=2.5, l=8.0, dk=5.0, k=1.8, hexs=0,
                     src="Screw for thermoplastics 2.5 x 8, button head with washer face (EJOT PT / WN 1411): d1 5.0, k 1.8, "
                         "core 1.40, pitch 1.12 (V, Boellhoff 8705 catalogue, https://media.boellhoff.com/files/pdf13/8705-self-tapping-fasteners-en.pdf). "
                         "Pilot in PA / PET 0.75 d = 1.9, engagement 1.7 d = 4.25 (V, same). Shank modelled Ø2.5 (major).",
                     desc='SCREW, THERMOPLASTICS, 2.5 X 8, PAN WASHER HEAD, WN 1411'),
    'pt_k25x6': dict(folder='ejot_pt-screw-k25', name='screw-pt-k25x6', kind='screw', d=2.5, l=6.0, dk=5.0, k=1.8, hexs=0,
                     src="As screw-pt-k25x8, length 6 (WN 1411 2.5 x 6, V).",
                     desc='SCREW, THERMOPLASTICS, 2.5 X 6, PAN WASHER HEAD, WN 1411'),
    'washer_m25_l': dict(folder='din9021_washer-m2-5', name='washer-large-m2-5', kind='washer', d1=2.7, d2=8.0, h=0.8,
                         src="DIN 9021 / ISO 7093 M2.5: d1 2.7, d2 8.0, h 0.8 (U, from memory; AmazingHand BOM 'washer M2.5 OD 8').",
                         desc='WASHER, LARGE, M2.5, OD 8, DIN 9021'),
}
ROD_STOCK = 300.0              # both rod sizes are bought as 300 mm lengths (user, 2026-12-18) and cut per design
ROD = {   # size -> folder, major Ø, source text of the thread (thread not modelled: plain cylinder at the major Ø)
    'M2': dict(folder='m2_threaded-rod', d=2.0,
               thread="M2 x 0.4 threaded rod (DIN 975 / 976-1). Pitch 0.4, pitch Ø 1.740, internal minor Ø 1.567 (V, "
                      "machiningdoctor / amesweb thread charts). Modelled as a plain Ø2.0 cylinder."),
    'M3': dict(folder='m3_threaded-rod', d=3.0,
               thread="M3 x 0.5 threaded rod (DIN 975 / 976-1). Pitch 0.5, pitch Ø 2.675, internal minor Ø 2.459, tap drill "
                      "2.5 (U, ISO 724 / ISO 2306 values from memory). Modelled as a plain Ø3.0 cylinder."),
}


def rod_spec(size, L):
    """SPECS entry for a threaded rod of `size` ('M2' / 'M3') cut to L mm from the 300 stock (L == ROD_STOCK: the
    uncut stock length). Any cut length: register it with SPECS[key] = rod_spec(size, L), add a PARTS.md row with the
    returned name (LIB number, folder base/<size>_threaded-rod), then run `gen_base_hardware.py --build <key>`."""
    r = ROD[size]
    ls = f"{L:g}"
    sz = size.lower()
    if L == ROD_STOCK:
        src = (f"{size} threaded rod, {ls} mm stock length as bought (user, 2026-12-18: '{sz} threaded rods', "
               f"300 mm stock). {r['thread']}")
        desc = f"ROD, THREADED, {size} X {ls}, STOCK LENGTH"
    elif size == 'M2':     # wording of the first M2 cuts (v5m, LIB-0020 .. 0022), kept so their scripts stay identical
        src = (f"M2 x 0.4 threaded rod (DIN 975 / 976-1), cut to {L} from 300 mm stock (AmazingHand BOM 'M2 threaded "
               "rod 300 mm'). Pitch 0.4, pitch Ø 1.740, internal minor Ø 1.567 (V, machiningdoctor / amesweb thread "
               "charts). Modelled as a plain Ø2.0 cylinder.")
        desc = f"ROD, THREADED, M2 X {L}, CUT FROM 300 STOCK"
    else:
        src = f"{size} threaded rod cut to {ls} from the 300 mm stock. {r['thread']}"
        desc = f"ROD, THREADED, {size} X {ls}, CUT FROM 300 STOCK"
    name = f"threaded-rod-{sz}x{(str(L) if size == 'M2' and L != ROD_STOCK else ls).replace('.', '-')}"
    return dict(folder=r['folder'], name=name, kind='rod', d=r['d'], l=L, src=src, desc=desc)


for _k, _L in (('rod_k0', 36.7), ('rod_k1', 20.3), ('rod_curl', 11.5)):
    SPECS[_k] = rod_spec('M2', _L)
SPECS['rod_m2_300'] = rod_spec('M2', ROD_STOCK)
SPECS['rod_m3_300'] = rod_spec('M3', ROD_STOCK)

# Dowels added 2026-12-18 (in stock: user 'm3 pins in length 4,6,8,10,12,14 and 16 mm, m2 pins in length 12 mm';
# confirmed hardened dowels ISO 8734 m6)
SPECS['dowel_3x14'] = dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x14', kind='dowel', d=3.0, l=14.0, c=0.5,
                           src=DOWEL_SRC, desc='PIN, DOWEL, D3 X 14, HARDENED, M6, ISO 8734')
SPECS['dowel_3x16'] = dict(folder='iso8734_dowel-pin-d3', name='dowel-pin-d3x16', kind='dowel', d=3.0, l=16.0, c=0.5,
                           src=DOWEL_SRC, desc='PIN, DOWEL, D3 X 16, HARDENED, M6, ISO 8734')
SPECS['dowel_2x12'] = dict(folder='iso8734_dowel-pin-d2', name='dowel-pin-d2x12', kind='dowel', d=2.0, l=12.0, c=0.35,
                           src=SPECS['dowel_2x8']['src'], desc='PIN, DOWEL, D2 X 12, HARDENED, M6, ISO 8734')

# In stock (user, 2026-12-18): True = the user has it, a string = what applies instead; keys left out: not stated.
STOCK = {'dowel_3x4': True, 'dowel_3x6': True, 'dowel_3x8': True, 'dowel_3x10': True, 'dowel_3x12': True,
         'dowel_3x14': True, 'dowel_3x16': True, 'dowel_3x18': 'NO (use 3 x 16)', 'dowel_2x12': True,
         'ball_joint': True, 'ball_joint_cut': 'cut from an L19', 'rod_k0': 'cut from 300', 'rod_k1': 'cut from 300',
         'rod_curl': 'cut from 300', 'rod_m2_300': True, 'rod_m3_300': True}


def stock_text(key):
    v = STOCK.get(key)
    return v if isinstance(v, str) else ('yes' if v else 'not stated')

CONV = {
    'dowel': "origin at the pin's centre (half length), axis +Z; ends at z = +-l/2.",
    'rod': "origin at the rod's centre (half length), axis +Z; ends at z = +-l/2.",
    'nut': "origin at the nut's centre, axis +Z; faces at z = +-m/2; flats parallel to the XZ plane (corners on +-X).",
    'washer': "origin at the centre of the bottom face, axis +Z; top face at z = h.",
    'screw': "origin at the centre of the head's underside (bearing face), shank along -Z (tip at z = -l), head +Z (0 .. k).",
    'bushing': "origin at the centre of the flange's outer face, axis +Z pointing into the housing: flange z 0 .. b2, sleeve "
               "to z b1 (the housing face lies on z = 0 when the flange is counterbored flush, z = b2 when it stands proud).",
    'balljoint': "origin at the ball centre. Two bodies: the socket (rod end) and the ball. The ball's bore and the socket "
                 "plate's normal are along +Z (ball collars to z +-2.9); the shank runs from the ball along +X (thread bore "
                 "opens at x = shank end). Placing a socket: matrix columns = rod direction (ball -> other end), plate normal x "
                 "rod, plate normal; placing a ball: its Z along the screw.",
}


def pn_of(key):
    nm = SPECS[key]['name']
    for pn, row in parts.register().items():
        if row.get('Name') == nm and pn.startswith('LIB-'):
            return pn
    return None


def fname(key):
    pn = pn_of(key) or 'LIB-XXXX'
    return f"{pn}_{SPECS[key]['name']}"


BASE = os.environ.get('BASE_HW_ROOT', 'base')      # tests: an absolute scratch folder instead of base/


def path(key, ext, sub=''):
    """Repo-relative path of the part's STEP / STL (ext 'step', 'stl'; sub '_socket' / '_ball' for the ball joint's
    two bodies) or script (ext 'json' / 'sc', in cad/)."""
    s = SPECS[key]
    if ext in ('json', 'sc'):
        return f"{BASE}/{s['folder']}/cad/{fname(key)}.{ext}"
    return f"{BASE}/{s['folder']}/{fname(key)}{sub}.{ext}"


def subs(key):
    """The exported files of a part: one per body for the ball joint (socket and ball move against each other)."""
    return ('_socket', '_ball') if SPECS[key]['kind'] == 'balljoint' else ('',)


# ---------------------------------------------------------------- geometry
def frustum(r0, r1, h):
    return math.pi * h * (r0 * r0 + r0 * r1 + r1 * r1) / 3


def cap(r, h):
    """Spherical cap of height h on a sphere r."""
    return math.pi * h * h * (3 * r - h) / 3


def hexagon(s):
    """Hexagon across flats s, corners on +-X (flats parallel to XZ)."""
    r = s / math.sqrt(3)
    return [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]


BJ = dict(ball_d=5.0, flat=2.07, collar_d=2.8, collar=2.9, bore=2.0, head_d=7.5, plate_t=2.5, plate_w=4.6,
          shank_d=4.0, shank0=6.5, thread_d=1.8, thread_bottom=7.0, cavity_d=5.1)


def script(key):
    """(commands, analytic volumes {body: mm3}, bbox ((x0,y0,z0),(x1,y1,z1)) of the whole part)."""
    s = SPECS[key]
    pn = pn_of(key) or 'LIB-XXXX'
    fn = fname(key)
    cm = []

    def c(command, **p):
        cm.append({"command": command, "params": p})

    def par(name, val, why):
        c("parameters.add", name=name, expression=f"{fx(val)} mm", comment=why)

    def cyl(d, z0, z1, op, body, name, x=0.0, y=0.0, axis=(0, 0, 1)):
        p = dict(diameter=f"{fx(d)} mm", height=f"{fx(z1 - z0)} mm", operation=op, name=name)
        if axis == (0, 0, 1):
            p['base'] = [fx(x), fx(y), fx(z0)]
        else:                                  # along +X from x = z0
            p['base'] = [fx(z0), fx(x), fx(y)]
        p['axis'] = list(axis)
        p.update({"body_name": body} if op == "new" else {"targets": [body]})
        c("solid.cylinder", **p)

    def cone(d0, d1, z0, h, op, body, name):
        c("solid.cone", diameter=f"{fx(d0)} mm", top_diameter=f"{fx(d1)} mm", height=f"{fx(h)} mm", base=[0, 0, fx(z0)],
          axis=[0, 0, 1] if h > 0 else [0, 0, -1], operation=op, targets=[body], name=name) if op != 'new' else None

    c("document.metadata.set", values={"part_number": pn, "description": s['desc'], "revision": "-", "project": "base"})
    k = s['kind']
    vol = {}
    if k in ('dowel', 'rod'):
        d, L = s['d'], s['l']
        ch = s.get('c', 0.0)
        par('d_nominal', d, 'nominal diameter')
        par('length', L, 'nominal length')
        if ch:
            par('chamfer', ch, '45 deg end chamfer (simplified end shape)')
            cyl(d, -L / 2 + ch, L / 2 - ch, "new", fn, "Body")
            for sg, nm in ((-1, "ChamferLo"), (1, "ChamferHi")):
                c("solid.cone", diameter=f"{fx(d)} mm", top_diameter=f"{fx(d - 2 * ch)} mm", height=f"{fx(ch)} mm",
                  base=[0, 0, fx(sg * (L / 2 - ch))], axis=[0, 0, sg], operation="join", targets=[fn], name=nm)
            vol[fn] = math.pi * d * d / 4 * (L - 2 * ch) + 2 * frustum(d / 2, d / 2 - ch, ch)
        else:
            cyl(d, -L / 2, L / 2, "new", fn, "Body")
            vol[fn] = math.pi * d * d / 4 * L
        bb = ((-d / 2, -d / 2, -L / 2), (d / 2, d / 2, L / 2))
    elif k == 'nut':
        sw, m, bore = s['s'], s['m'], s['bore']
        par('across_flats', sw, 'width across flats')
        par('nut_height', m, 'height')
        c("sketch.create", plane="XY", offset=f"{fx(-m / 2)} mm", name="Hex_sk")
        c("sketch.line", points=[[fx(x), fx(y)] for x, y in hexagon(sw)], closed=True)
        c("sketch.finish")
        c("solid.extrude", distance=f"{fx(m)} mm", operation="new", body_name=fn, name="Hex")
        cyl(bore, -m / 2 - 0.5, m / 2 + 0.5, "cut", fn, "Bore")
        vol[fn] = (3 * math.sqrt(3) / 2 * (sw / math.sqrt(3)) ** 2 - math.pi * bore * bore / 4) * m
        e = sw / math.sqrt(3)
        bb = ((-e, -sw / 2, -m / 2), (e, sw / 2, m / 2))
    elif k == 'washer':
        d1, d2, h = s['d1'], s['d2'], s['h']
        par('d1', d1, 'inner diameter')
        par('d2', d2, 'outer diameter')
        par('thickness', h, 'thickness')
        cyl(d2, 0, h, "new", fn, "Disc")
        cyl(d1, -0.5, h + 0.5, "cut", fn, "Bore")
        vol[fn] = math.pi / 4 * (d2 * d2 - d1 * d1) * h
        bb = ((-d2 / 2, -d2 / 2, 0), (d2 / 2, d2 / 2, h))
    elif k == 'screw':
        d, L, dk, kk, hs = s['d'], s['l'], s['dk'], s['k'], s['hexs']
        par('d_nominal', d, 'nominal (major) diameter: thread not modelled')
        par('length', L, 'length under the head')
        par('dk', dk, 'head diameter')
        par('head_height', kk, 'head height')
        cyl(dk, 0, kk, "new", fn, "Head")
        cyl(d, -L, 0.01, "join", fn, "Shank")
        v = math.pi / 4 * (dk * dk * kk + d * d * L)
        if hs:
            depth = 0.6 * kk
            c("sketch.create", plane="XY", offset=f"{fx(kk - depth)} mm", name="Socket_sk")
            c("sketch.line", points=[[fx(x), fx(y)] for x, y in hexagon(hs)], closed=True)
            c("sketch.finish")
            c("solid.extrude", distance=f"{fx(depth + 0.5)} mm", operation="cut", targets=[fn], name="Socket")
            v -= 3 * math.sqrt(3) / 2 * (hs / math.sqrt(3)) ** 2 * depth
        vol[fn] = v
        bb = ((-dk / 2, -dk / 2, -L), (dk / 2, dk / 2, kk))
    elif k == 'bushing':
        d1, d2, d3, b1, b2 = s['d1'], s['d2'], s['d3'], s['b1'], s['b2']
        for nm, v_, why in (('d1', d1, 'inner diameter after press-in (E10 mid)'), ('d2', d2, 'outer diameter (housing H7)'),
                            ('d3', d3, 'flange diameter'), ('b1', b1, 'overall length'), ('b2', b2, 'flange thickness')):
            par(nm, v_, why)
        cyl(d3, 0, b2, "new", fn, "Flange")
        cyl(d2, b2 - 0.01, b1, "join", fn, "Sleeve")
        cyl(d1, -0.5, b1 + 0.5, "cut", fn, "Bore")
        vol[fn] = math.pi / 4 * (d3 * d3 * b2 + d2 * d2 * (b1 - b2) - d1 * d1 * b1)
        bb = ((-d3 / 2, -d3 / 2, 0), (d3 / 2, d3 / 2, b1))
    elif k == 'balljoint':
        b = BJ
        se = s['shank_end']
        for nm, v_, why in (('ball_d', b['ball_d'], 'ball diameter'), ('head_d', b['head_d'], 'socket head diameter'),
                            ('plate_t', b['plate_t'], 'socket plate thickness'), ('shank_end', se, 'ball centre to shank end'),
                            ('thread_bottom', b['thread_bottom'], 'ball centre to the bottom of the shank thread bore'),
                            ('cavity_d', b['cavity_d'], 'socket cavity, drawn 0.05 per side over the ball')):
            par(nm, v_, why)
        so, bl = f"{fn}_socket", f"{fn}_ball"
        t2, r = b['plate_t'] / 2, b['head_d'] / 2
        cyl(b['head_d'], -t2, t2, "new", so, "Head")
        c("solid.box", length=f"{fx(b['shank0'] + 0.3)} mm", width=f"{fx(b['plate_w'])} mm", height=f"{fx(b['plate_t'])} mm",
          center=[fx((b['shank0'] + 0.3) / 2), 0, 0], operation="join", targets=[so], name="Plate")
        cyl(b['shank_d'], b['shank0'], se, "join", so, "Shank", axis=(1, 0, 0))
        cyl(b['thread_d'], b['thread_bottom'], se + 0.5, "cut", so, "ThreadBore", axis=(1, 0, 0))
        c("solid.sphere", diameter=f"{fx(b['cavity_d'])} mm", center=[0, 0, 0], operation="cut", targets=[so], name="Cavity")
        # ball: sphere, flats, collars, bore
        c("solid.sphere", diameter=f"{fx(b['ball_d'])} mm", center=[0, 0, 0], operation="new", body_name=bl, name="Ball")
        for sg, nm in ((1, "FlatHi"), (-1, "FlatLo")):
            c("solid.box", length="8 mm", width="8 mm", height="2 mm", center=[0, 0, fx(sg * (b['flat'] + 1.0))],
              operation="cut", targets=[bl], name=nm)
            z0, z1 = sorted((sg * (b['flat'] - 0.3), sg * b['collar']))
            cyl(b['collar_d'], z0, z1, "join", bl, f"Collar{nm[4:]}")
        cyl(b['bore'], -b['collar'] - 0.5, b['collar'] + 0.5, "cut", bl, "Bore")
        # analytic volumes
        R_ = b['ball_d'] / 2
        hcap = R_ - b['flat']
        rc, rb = b['collar_d'] / 2, b['bore'] / 2
        ball = 4 / 3 * math.pi * R_ ** 3 - 2 * cap(R_, hcap) + 2 * math.pi * rc * rc * (b['collar'] - b['flat'])
        # bore through the sphere zone (a cylinder of radius rb through a sphere slab |z| <= flat) + collars
        ball -= math.pi * rb * rb * 2 * b['collar']
        vol[bl] = ball
        rcv = b['cavity_d'] / 2
        plate = math.pi * r * r * b['plate_t'] + (b['shank0'] + 0.3) * b['plate_w'] * b['plate_t']
        # plate box overlap with the head disc: box x 0 .. shank0+0.3, |y| <= w/2 inside the circle r
        hw = b['plate_w'] / 2
        a = math.asin(hw / r)
        seg = r * r * a + hw * math.sqrt(r * r - hw * hw)        # area of the disc's half with |y| <= hw, x >= 0
        plate -= seg * b['plate_t']
        # shank (Ø4 from shank0 to se) overlaps the plate box from shank0 to shank0+0.3: |z| <= t2 part of the circle
        rs = b['shank_d'] / 2
        lens = 2 * (t2 * math.sqrt(rs * rs - t2 * t2) + rs * rs * math.asin(t2 / rs))     # circle area with |z| <= t2
        shank = math.pi * rs * rs * (se - b['shank0']) - lens * 0.3
        thread = math.pi * (b['thread_d'] / 2) ** 2 * (se - b['thread_bottom'])
        # cavity: sphere slab |z| <= t2, inside the plate (head disc covers r <= 2.55 everywhere)
        cav = math.pi * (rcv * rcv * 2 * t2 - 2 * t2 ** 3 / 3)
        vol[so] = plate + shank - thread - cav
        bb = ((-r, -r, -b['collar']), (se, r, b['collar']))
    else:
        raise ValueError(k)
    for sub in subs(key):
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl')):
            p = dict(path=path(key, ext, sub), bodies=[fn + sub])
            if ext == 'stl':
                p['quality'] = 'fine'
            c(cmd, **p)
    return cm, vol, bb


def write(key):
    cm, vol, bb = script(key)
    out = path(key, 'json')
    os.makedirs(os.path.join(ROOT, os.path.dirname(out)), exist_ok=True)
    with open(os.path.join(ROOT, out), 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    return out, vol, bb


def build(key):
    """Run the script (exports included), eval the .sc: {body: (volume, bbox)} + the analytic volumes."""
    js, vol, bb = write(key)
    sc = path(key, 'sc')
    p = subprocess.run(CAP + ['solidcraft-cli', 'run', js, '--save', sc], cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, (key, p.stdout[-800:], p.stderr[-800:])
    ev = json.loads(subprocess.run(CAP + ['solidcraft-cli', 'eval', sc], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    got = {b['name']: (b['volume_mm3'], b.get('bbox')) for b in ev['bodies']}
    errs = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if t.get('error') or t.get('warning')]
    return dict(key=key, analytic=vol, built=got, bbox=bb, errors=errs)


def evaluate(key):
    """Eval the part's existing .sc without rebuilding it (its script and files stay untouched): used to fill SOURCE.md
    for the other parts of a folder when only some parts are built."""
    _, vol, bb = script(key)
    ev = json.loads(subprocess.run(CAP + ['solidcraft-cli', 'eval', path(key, 'sc')], cwd=ROOT, capture_output=True, text=True,
                                   check=True).stdout)
    got = {b['name']: (b['volume_mm3'], b.get('bbox')) for b in ev['bodies']}
    errs = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if t.get('error') or t.get('warning')]
    return dict(key=key, analytic=vol, built=got, bbox=bb, errors=errs)


def source_md(folder, results):
    keys = sorted((k for k in SPECS if SPECS[k]['folder'] == folder), key=lambda k: SPECS[k].get('l', 0))
    s0 = SPECS[keys[0]]
    lines = [f"# {folder}: our model of a standard bought part (base/)", "",
             "Generated by `tools/gen_base_hardware.py` (do not hand-edit; rerun `python3 tools/gen_base_hardware.py --build`). "
             "First used by `articulated_finger/concepts/v5_materials` (v5m). Threads are not modelled.", "",
             "| PN | Name | Description | In stock (2026-12-18) | Script | STEP / STL |", "|---|---|---|---|---|---|"]
    for k in keys:
        pn = pn_of(k) or 'LIB-XXXX'
        files = ', '.join(f"[{fname(k)}{sb}.step]({fname(k)}{sb}.step) / [.stl]({fname(k)}{sb}.stl)" for sb in subs(k))
        lines.append(f"| {pn} | {SPECS[k]['name']} | {SPECS[k]['desc']} | {stock_text(k)} | [cad/{fname(k)}.json](cad/{fname(k)}.json) | {files} |")
    lines += ["", "## Source and dimensions", "", "V = from a standard table, datasheet or the vendor's model; U = UNVERIFIED "
              "(shop listing, memory or derived). Check every U value on the real part before relying on it.", ""]
    for src in dict.fromkeys(SPECS[k]['src'] for k in keys):
        lines += [f"- {src}"]
    dims = []
    for k in keys:
        sp = {kk: v for kk, v in SPECS[k].items() if kk not in ('folder', 'name', 'kind', 'src', 'desc')}
        if SPECS[k]['kind'] == 'balljoint':
            sp.update(BJ)
        dims.append(f"- `{SPECS[k]['name']}`: " + ', '.join(f"{kk} {v}" for kk, v in sp.items()))
    lines += ["", "Drawn dimensions (mm):", ""] + dims
    lines += ["", "## Origin and axes (for placing it in an assembly)", "", f"- {CONV[s0['kind']]}"]
    lines += ["", "## Built model (`solidcraft-cli eval` of the .sc)", "",
              "| Part | Body | Volume built (mm3) | Volume analytic (mm3) | Error | bbox built (mm) |", "|---|---|---|---|---|---|"]
    for k in keys:
        r = results.get(k)
        if not r:
            continue
        for body, (v, bbx) in r['built'].items():
            a = r['analytic'].get(body)
            err = f"{(v / a - 1) * 100:+.3f} %" if a else '-'
            bbs = (f"{[round(q, 3) for q in bbx['min']]} .. {[round(q, 3) for q in bbx['max']]}" if isinstance(bbx, dict) and 'min' in bbx
                   else str(bbx))
            lines.append(f"| {SPECS[k]['name']} | {body} | {v:.3f} | {a:.3f} | {err} | {bbs} |")
        if r['errors']:
            lines.append(f"| {SPECS[k]['name']} | timeline errors / warnings | {r['errors']} | | | |")
    lines += ["", "## Licence", "", "Own model of a standard part, made in this repo (no vendor file)."]
    with open(os.path.join(ROOT, BASE, folder, 'SOURCE.md'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


def main(argv):
    keys = [a for a in argv if not a.startswith('--')] or list(SPECS)
    if '--build' not in argv:
        for k in keys:
            print(write(k)[0])
        return 0
    res = {}
    bad = 0
    for k in keys:
        r = build(k)
        res[k] = r
        for body, (v, _) in r['built'].items():
            a = r['analytic'].get(body)
            e = abs(v / a - 1) if a else 1
            bad += e > 0.005 or bool(r['errors'])
            print(f"{k:14} {body:44} built {v:9.3f} analytic {a if a is None else round(a, 3)} err {e * 100:.3f} % {r['errors'] or ''}")
    for folder in dict.fromkeys(SPECS[k]['folder'] for k in keys):
        for k in SPECS:            # parts of this folder not built now: eval their existing .sc (not rebuilt)
            if SPECS[k]['folder'] == folder and k not in res:
                res[k] = evaluate(k)
        source_md(folder, res)
    print('FAIL' if bad else 'all base parts: volume == analytic (<= 0.5 %), no timeline errors')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
