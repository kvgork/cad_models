"""Animations of the v5 (3 motions) concept models: one GIF per concept per movement.

    python3 articulated_finger/tools/anim_v5_concepts.py anim [C2 ...] [--moves rotate,close,sway] [--jobs N] [--keep DIR]
        -> concepts/v5_3dof/docs/anim/<concept>_<movement>.gif  and  <concept>_all.gif (the three one after the other)
           (default: the live concepts, gen_v5_concepts.LIVE; the superseded / rejected ones write into their own folder)
    python3 articulated_finger/tools/anim_v5_concepts.py frame <key> <movement> <angle> <out.png>   (one frame, to try a camera)

Each movement runs alone, the finger otherwise straight and centred:
  rotate  MCP 0 -> 90 -> 0, PIP 0
  close   PIP 0 -> 90 -> 0 (DIP follows its link), MCP 0
  sway    0 -> +20 -> -20 -> 0, MCP 0, PIP 0
The pose (sway, MCP, PIP) is turned into servo inputs by fingerv5's inverse model, so in A (curl servo on the yoke,
coupled to the MCP) both `rotate` and `close` use the compensated curl input: the picture shows the one movement only.
Every frame is one `solidcraft-cli snapshot` of the built concept .sc with the pose driven on top (as
gen_v5_concepts.shots: each input driven with the other two locked by joint.limits min = max); nothing is saved.
Before rendering, one `run --results` per concept reads the joints back at every pose and asserts
sway / MCP / PIP / DIP == wanted (<= 0.5 deg), so a movement that did not happen fails here instead of looping still.
The concept scripts have no export steps (asserted by the generator), and this tool runs none of them anyway.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5_concepts as v5  # noqa: E402

ROOT = f.ROOT
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
MODEL = v5.MODELS
SIZE = 640                     # px, square
FPS = 12.5                     # 80 ms per frame
HOLD = 5                       # the end poses stay this many frame times
BG = '#ffffff'                 # the frames are rendered transparent and laid on this (a flat colour keeps the GIF small)
J4 = ("SWAY", "MCP", "PIP", "DIP")


def _updown(top, n):
    """0 -> top -> 0 in 2 n frames (the ends once each)."""
    up = [top * k / n for k in range(n + 1)]
    return up + up[-2:0:-1]


def _sway(top, n):
    """0 -> +top -> -top -> 0 in 4 n frames."""
    up = [top * k / n for k in range(n + 1)]
    return up + up[-2::-1] + [-v for v in up[1:]] + [-v for v in up[-2:0:-1]]


# movement: (label, angle values per frame, angle -> (sway, MCP, PIP), camera)
# camera: yaw 0 looks from -Y, 90 from -X, 180 from +Y; pitch > 0 from above
SIDE = {"target": [-15, 0, 78], "yaw": 168, "pitch": 8, "distance": 255}      # from +Y, along the joint axes (servos behind)
# lane concepts: the servos stand in single file under the knuckle, the model is twice as tall
LANE_CAM = {'rotate': {"target": [-8, 0, 52], "yaw": 160, "pitch": 6, "distance": 400},
            'close': {"target": [-8, 0, 52], "yaw": 160, "pitch": 6, "distance": 400},
            'sway': {"target": [8, 0, 52], "yaw": 90, "pitch": 20, "distance": 400}}
MOVES = {
    'rotate': ("rotate: MCP", _updown(m5.MCP_T, 15), lambda a: (0.0, a, 0.0),
               SIDE),
    'close': ("close: PIP", _updown(m5.PIP_T, 15), lambda a: (0.0, 0.0, a),
              SIDE),
    'sway': ("sway", _sway(m5.SWAY_T, 8), lambda a: (a, 0.0, 0.0),
             {"target": [8, 0, 78], "yaw": 90, "pitch": 28, "distance": 275}),
}


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def _lim(j, lo, hi):
    return {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}


def drive_cmds(M, info, pose, cur=None):
    """Commands that take the built file to pose (sway, MCP, PIP): each input driven, the other two locked."""
    inputs, lims = info['inputs'], info['input_limits']
    cur, cm = list(cur or (0.0, 0.0, 0.0)), []
    for i, v in M.path(tuple(cur), tuple(M.inverse(*pose))):
        cm += [_lim(inputs[k], cur[k], cur[k]) for k in range(3) if k != i]
        cm += [_lim(inputs[i], *lims[i]), {"command": "joint.drive", "params": {"joint": inputs[i], "value": round(v, 4)}}]
        cur[i] = v
    return cm, cur


class Scene:
    def __init__(self, key):
        self.key, self.M, self.name = key, MODEL[key], v5.NAMES[key]
        _, self.info = v5.build(key)                 # joint names and limits (nothing is written)
        self.sc = os.path.join(v5.cdir(key, 'cad'), self.name + '.sc')
        self.out = os.path.join(v5.cdir(key, 'docs'), 'anim')
        ev = json.loads(cli('eval', self.sc, capture_output=True, text=True, check=True).stdout)
        self.body = []
        for b in ev['bodies']:                       # colours as in the mechanism pictures (gen_v5_concepts.COLORS)
            col = next(cv for k, cv in v5.COLORS if b['name'].startswith(k))
            self.body += ['--body', f"{b['name']}:color={col}"]

    def check(self, poses):
        """Read the joints back at every pose: the movement really happens in the model."""
        cm, at, cur = [], [], None
        for p in poses:
            c, cur = drive_cmds(self.M, self.info, p, cur)
            cm += c + [{"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}]
            at.append(len(cm) - 1)
        with tempfile.TemporaryDirectory() as td:
            sf, rf = os.path.join(td, 's.json'), os.path.join(td, 'r.json')
            json.dump(cm, open(sf, 'w'))
            cli('run', sf, '--in', self.sc, '--results', '--json-out', rf, check=True, stdout=subprocess.DEVNULL)
            r = json.load(open(rf))
        assert len(r) == len(cm), (len(r), len(cm))
        worst = (0.0, None)
        for p, k in zip(poses, at):
            got = {j['name']: j['values'][0]['value'] for j in r[k]['joints'] if j.get('values')}
            want = (p[0], p[1], p[2], m5.dip_of_pip(p[2]))
            for j, w in zip(J4, want):
                worst = max(worst, (abs(got[j] - w), (p, j, round(got[j], 2), round(w, 2))), key=lambda q: q[0])
        assert worst[0] <= 0.5, worst
        return worst[0]

    def cam(self, mv):
        return LANE_CAM[mv] if 'lane' in self.info else MOVES[mv][3]

    def snap(self, pose, cam, out):
        cm, _ = drive_cmds(self.M, self.info, pose)
        cam = dict(cam, yaw=math.radians(cam['yaw']), pitch=math.radians(cam['pitch']))
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
            json.dump(cm, fh)
        try:
            cli('snapshot', fh.name, '--in', self.sc, '--out', out, '--width', str(SIZE), '--height', str(SIZE),
                '--camera', json.dumps(cam), '--no-grid', '--no-axes', '--transparent', *self.body, check=True,
                stdout=subprocess.DEVNULL)
        finally:
            os.unlink(fh.name)
        return out


def _font(px):
    from PIL import ImageFont
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def caption(png, name, label, angle):
    """Frame on the flat background with the caption: concept, movement, current angle."""
    from PIL import Image, ImageDraw
    im = Image.open(png).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG)
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    cid, _, rest = name.partition('_')
    d.text((14, 10), f"{cid} {rest}", font=_font(22), fill='#202428')
    d.text((14, 40), label, font=_font(20), fill='#2f7fd6')
    d.text((SIZE - 14, 40), f"{angle:+.0f}°" if angle else "0°", font=_font(20), fill='#2f7fd6', anchor='ra')
    return bg.convert('RGB')


def write_gif(frames, hold, out):
    """frames: RGB images; hold: indices that stay longer. One palette for all frames (no flicker)."""
    from PIL import Image
    n = len(frames)
    pick = frames[::max(1, n // 6)]
    strip = Image.new('RGB', (SIZE * len(pick), SIZE))
    for i, im in enumerate(pick):
        strip.paste(im, (SIZE * i, 0))
    pal = strip.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    from PIL import ImageChops, ImageColor
    bg, tab = ImageColor.getrgb(BG), pal.getpalette()
    k = min(range(len(tab) // 3), key=lambda i: sum((tab[3 * i + j] - bg[j]) ** 2 for j in range(3)))
    tab[3 * k:3 * k + 3] = bg
    pal = Image.new('P', (1, 1))
    pal.putpalette(tab)
    flat, q = Image.new('RGB', frames[0].size, bg), []
    for im in frames:
        qi = im.quantize(palette=pal, dither=Image.Dither.NONE)
        # PIL's nearest-colour lookup is coarse (white came out as a neighbouring light grey in some GIFs):
        # every pixel that is exactly BG gets BG's index, so the background is the same in all of them
        qi.paste(k, mask=ImageChops.difference(im, flat).convert('L').point(lambda v: 255 if v == 0 else 0))
        q.append(qi)
    ms = round(1000 / FPS)
    q[0].save(out, save_all=True, append_images=q[1:], loop=0, optimize=False, disposal=1,
              duration=[ms * (HOLD if i in hold else 1) for i in range(n)])


def anim(key, moves, jobs, keep=None):
    S = Scene(key)
    todo = {}                                         # (move, angle) -> png, unique poses only
    with tempfile.TemporaryDirectory() as td:
        fd = keep or td
        os.makedirs(fd, exist_ok=True)
        for mv in moves:
            for a in MOVES[mv][1]:
                todo.setdefault((mv, round(a, 3)), os.path.join(fd, f"{S.name}_{mv}_{a:+06.1f}.png"))
        err = S.check([MOVES[mv][2](a) for mv, a in todo])
        print(f"{S.name}: {len(todo)} poses read back, sway / MCP / PIP / DIP == wanted, max err {err:.3f} deg", flush=True)
        with ThreadPoolExecutor(jobs) as ex:
            list(ex.map(lambda it: S.snap(MOVES[it[0][0]][2](it[0][1]), S.cam(it[0][0]), it[1]), todo.items()))
        OUT = S.out
        os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
        every, ehold = [], set()
        for mv in moves:
            label, vals, _, _ = MOVES[mv]
            frames = [caption(todo[(mv, round(a, 3))], S.name, label, a) for a in vals]
            top = max(abs(a) for a in vals)
            hold = {i for i, a in enumerate(vals) if abs(a) == top or i == 0}
            out = os.path.join(OUT, f"{S.name}_{mv}.gif")
            write_gif(frames, hold, os.path.join(ROOT, out))
            print(out, len(frames), 'frames', os.path.getsize(os.path.join(ROOT, out)) // 1024, 'kB', flush=True)
            ehold |= {len(every) + i for i in hold}
            every += frames
        if len(moves) == len(MOVES):
            out = os.path.join(OUT, f"{S.name}_all.gif")
            write_gif(every, ehold, os.path.join(ROOT, out))
            print(out, len(every), 'frames', os.path.getsize(os.path.join(ROOT, out)) // 1024, 'kB', flush=True)


def main(argv):
    if argv[:1] == ['frame']:
        key, mv, a, out = argv[1], argv[2], float(argv[3]), os.path.abspath(argv[4])
        S = Scene(key)
        S.snap(MOVES[mv][2](a), S.cam(mv), out)
        caption(out, S.name, MOVES[mv][0], a).save(out)
        print(out)
        return
    if argv[:1] != ['anim']:
        sys.exit(__doc__)
    opt = {'--moves': ','.join(MOVES), '--jobs': '4', '--keep': None}
    keys, it = [], iter(argv[1:])
    for x in it:
        if x in opt:
            opt[x] = next(it)
        else:
            keys.append(x)
    moves = opt['--moves'].split(',')
    assert all(m in MOVES for m in moves) and all(k in MODEL for k in keys), (moves, keys)
    for key in keys or list(v5.LIVE):
        anim(key, moves, int(opt['--jobs']), opt['--keep'] and os.path.abspath(opt['--keep']))


if __name__ == '__main__':
    main(sys.argv[1:])
