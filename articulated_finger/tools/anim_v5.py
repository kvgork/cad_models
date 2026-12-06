"""Animations of the v5b manual finger (GRIP-9028): the hand levers move, the finger follows.

    python3 articulated_finger/tools/anim_v5.py anim [--moves rotate,close,sway] [--jobs N] [--keep DIR]
        -> v5b_differential-manual/docs/anim/v5b_<movement>.gif  and  v5b_all.gif (the three one after the other)
    python3 articulated_finger/tools/anim_v5.py frame <movement> <angle> <out.png>      (one frame, to try a camera)

Same method as anim_v5_concepts.py (its movements, pose driver, caption font and GIF writer are imported): each
movement runs alone, the pose (sway, MCP, PIP) goes through gen_v5's model (fingerv5.Lane) to the crank angle, every
frame is one `solidcraft-cli snapshot` of the built .sc with the pose driven on top, nothing is saved. Before
rendering, one `run --results` reads the joints back at every pose: sway / MCP / PIP / DIP == wanted and the three
hand shafts == the inverse model (<= 0.5 deg). The caption gives the finger angle and the three lever angles from
the straight pose: the two side levers as pad up / down, the curl lever as the CAD joint angle (about -X).
  rotate  MCP 0 -> 90 -> 0: both side levers the same way
  close   PIP 0 -> 90 -> 0: the top lever
  sway    0 -> +20 -> -20 -> 0: the side levers opposite ways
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
import anim_v5_concepts as ac  # noqa: E402
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402

ROOT, SIZE = f.ROOT, ac.SIZE
KEY, NAME = 'b', 'v5b'
M = v5.M
# camera: yaw 0 looks from -Y, 90 from -X, 180 from +Y, 270 from +X (the back, where the levers are)
BACK = {"target": [8, 0, 52], "yaw": 232, "pitch": 14, "distance": 310}
CAM = {'rotate': BACK, 'close': BACK, 'sway': {"target": [8, 0, 52], "yaw": 255, "pitch": 18, "distance": 310}}
COLORS = (('frame', '#c9ced6'), ('fork', '#8fa3bf'), ('cap', '#8fa3bf'), ('phalanx', '#e9e2d0'), ('crank-plate', '#b58ad6'),
          ('rod-curl', '#8a5cf0'), ('link-dorsal', '#b58ad6'), ('crankshaft-curl', '#8a5cf0'),
          ('rod-knuckle-long', '#e8761a'), ('crankshaft-knuckle-low', '#e8761a'),
          ('rod-knuckle-short', '#2fb36b'), ('crankshaft-knuckle-high', '#2fb36b'), ('link', '#7d8794'), ('pin', '#4a5059'))
LEVER_COL = {'V0': '#e8761a', 'V1': '#2fb36b', 'V2': '#8a5cf0'}


class Scene(ac.Scene):
    def __init__(self):                               # noqa: super().__init__ reads the concept folders
        self.key, self.M, self.name = KEY, M, NAME
        A, self.info = v5.build(KEY)                  # joint names and limits (nothing is written)
        self.sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
        self.out = f"{A.vdir}/docs/anim"
        ev = json.loads(ac.cli('eval', self.sc, capture_output=True, text=True, check=True).stdout)
        self.body = []
        for b in ev['bodies']:
            nm = b['name'].split('_', 1)[1]           # <PN>_<name>_<instance>
            col = LEVER_COL.get(b['name'].rsplit('_', 1)[1]) or next((cv for k, cv in COLORS if nm.startswith(k)), '#7d8794')
            self.body += ['--body', f"{b['name']}:color={col}"]

    def cam(self, mv):
        return CAM[mv]

    def check(self, poses):
        """As the concepts' check, plus the hand shafts against the inverse model."""
        err = super().check(poses)
        cm, at, cur = [], [], None
        for p in poses:
            c, cur = ac.drive_cmds(self.M, self.info, p, cur)
            cm += c + [{"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}]
            at.append(len(cm) - 1)
        with tempfile.TemporaryDirectory() as td:
            sf, rf = os.path.join(td, 's.json'), os.path.join(td, 'r.json')
            json.dump(cm, open(sf, 'w'))
            ac.cli('run', sf, '--in', self.sc, '--results', '--json-out', rf, check=True, stdout=subprocess.DEVNULL)
            r = json.load(open(rf))
        worst = (0.0, None)
        for p, k in zip(poses, at):
            got = {j['name']: j['values'][0]['value'] for j in r[k]['joints'] if j.get('values')}
            for j, w in zip(self.info['horns'], levers(p)):
                worst = max(worst, (abs(got[j] - w), (p, j, round(got[j], 2), round(w, 2))), key=lambda q: q[0])
        assert worst[0] <= 0.5, worst
        return max(err, worst[0])


def levers(pose):
    return M.horns(*M.inverse(*pose))


def caption(png, label, angle, pose):
    from PIL import Image, ImageDraw
    im = Image.open(png).convert('RGBA')
    bg = Image.new('RGBA', im.size, ac.BG)
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    d.text((14, 10), "v5b manual finger (GRIP-9028)", font=ac._font(22), fill='#202428')
    d.text((14, 40), label, font=ac._font(20), fill='#2f7fd6')
    d.text((SIZE - 14, 40), f"{angle:+.0f}°" if angle else "0°", font=ac._font(20), fill='#2f7fd6', anchor='ra')
    lv = levers(pose)
    x = 14
    d.text((x, SIZE - 34), "levers:", font=ac._font(18), fill='#202428')
    x += 78
    for nm, v, col in (("low", lv[0], LEVER_COL['V0']), ("high", lv[1], LEVER_COL['V1']), ("curl", lv[2], LEVER_COL['V2'])):
        up = {"low": -v, "high": v}.get(nm)           # side levers: pad up / down; curl lever: signed angle
        t = f"{nm} {v:+.0f}°" if up is None else f"{nm} {'↑' if up > 0.5 else '↓' if up < -0.5 else ''}{abs(up):.0f}°"
        d.text((x, SIZE - 34), t, font=ac._font(18), fill=col)
        x += 150
    return bg.convert('RGB')


def anim(moves, jobs, keep=None):
    S = Scene()
    MV = ac.MOVES
    todo = {}
    with tempfile.TemporaryDirectory() as td:
        fd = keep or td
        os.makedirs(fd, exist_ok=True)
        for mv in moves:
            for a in MV[mv][1]:
                todo.setdefault((mv, round(a, 3)), os.path.join(fd, f"{NAME}_{mv}_{a:+06.1f}.png"))
        err = S.check([MV[mv][2](a) for mv, a in todo])
        print(f"{NAME}: {len(todo)} poses read back, sway / MCP / PIP / DIP and the 3 hand shafts == model, max err {err:.3f} deg", flush=True)
        with ThreadPoolExecutor(jobs) as ex:
            list(ex.map(lambda it: S.snap(MV[it[0][0]][2](it[0][1]), S.cam(it[0][0]), it[1]), todo.items()))
        os.makedirs(os.path.join(ROOT, S.out), exist_ok=True)
        every, ehold = [], set()
        for mv in moves:
            label, vals, pose, _ = MV[mv]
            frames = [caption(todo[(mv, round(a, 3))], label, a, pose(a)) for a in vals]
            top = max(abs(a) for a in vals)
            hold = {i for i, a in enumerate(vals) if abs(a) == top or i == 0}
            out = os.path.join(S.out, f"{NAME}_{mv}.gif")
            ac.write_gif(frames, hold, os.path.join(ROOT, out))
            print(out, len(frames), 'frames', os.path.getsize(os.path.join(ROOT, out)) // 1024, 'kB', flush=True)
            ehold |= {len(every) + i for i in hold}
            every += frames
        if len(moves) == len(MV):
            out = os.path.join(S.out, f"{NAME}_all.gif")
            ac.write_gif(every, ehold, os.path.join(ROOT, out))
            print(out, len(every), 'frames', os.path.getsize(os.path.join(ROOT, out)) // 1024, 'kB', flush=True)


def main(argv):
    if argv[:1] == ['frame']:
        mv, a, out = argv[1], float(argv[2]), os.path.abspath(argv[3])
        S = Scene()
        S.snap(ac.MOVES[mv][2](a), S.cam(mv), out)
        caption(out, ac.MOVES[mv][0], a, ac.MOVES[mv][2](a)).save(out)
        print(out)
        return
    if argv[:1] != ['anim']:
        sys.exit(__doc__)
    opt = {'--moves': ','.join(ac.MOVES), '--jobs': '4', '--keep': None}
    it = iter(argv[1:])
    for x in it:
        opt[x] = next(it)
    moves = opt['--moves'].split(',')
    assert all(m in ac.MOVES for m in moves), moves
    anim(moves, int(opt['--jobs']), opt['--keep'] and os.path.abspath(opt['--keep']))


if __name__ == '__main__':
    main(sys.argv[1:])
