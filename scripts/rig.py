"""SAJAGAT Stickman Rig — skeletal 2D rig with 2-bone IK, easing, squash & stretch,
secondary motion, blinking, lip-sync mouth, expressions and a reusable motion library.
Pure Python + PIL, renders headless frame by frame. No video quota used.
Coordinate system: character local space, origin at ground under character, y up, px.
"""
import math
from PIL import Image, ImageDraw, ImageFont

# ---------- easing ----------
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, k): return a + (b - a) * k
def ease_in_out(k): k = clamp(k); return k * k * (3 - 2 * k)
def ease_out(k): k = clamp(k); return 1 - (1 - k) ** 3
def ease_out_back(k, s=1.9):
    k = clamp(k); return 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2
def ease_in(k): k = clamp(k); return k ** 3
def bounce_out(k):
    k = clamp(k)
    if k < 1/2.75: return 7.5625 * k * k
    if k < 2/2.75: k -= 1.5/2.75; return 7.5625 * k * k + 0.75
    if k < 2.5/2.75: k -= 2.25/2.75; return 7.5625 * k * k + 0.9375
    k -= 2.625/2.75; return 7.5625 * k * k + 0.984375

# ---------- 2-bone IK ----------
def ik(root, target, l1, l2, bend=1):
    """Return (joint, end) for a 2-bone chain root->joint->end reaching target.
    bend=+1 joint bulges to one side, -1 the other."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    maxd = (l1 + l2) * 0.999
    if d > maxd:
        dx, dy = dx / d * maxd, dy / d * maxd
        d = maxd
    if d < 1e-6: d = 1e-6
    a = (l1*l1 - l2*l2 + d*d) / (2 * d)
    h = math.sqrt(max(0.0, l1*l1 - a*a))
    ux, uy = dx / d, dy / d
    mx, my = root[0] + ux * a, root[1] + uy * a
    joint = (mx - uy * h * bend, my + ux * h * bend)
    end = (root[0] + dx, root[1] + dy)
    return joint, end

# ---------- pose ----------
# Pose fields (local space, y up):
#  x,y root offset; hip_h hip height; lean torso lean rad; squash 1=normal (<1 squashed)
#  head_tilt, look (-1..1), expr, mouth (0..1 open)
#  handL/handR, footL/footR IK targets; elbowL/R, kneeL/R bend signs
BASE = dict(x=0, y=0, hip_h=330, lean=0.0, squash=1.0, head_tilt=0.0, look=0.0,
            expr='happy', mouth=0.0,
            handL=(-150, 330), handR=(150, 330), footL=(-70, 0), footR=(70, 0),
            elbowL=-1, elbowR=1, kneeL=1, kneeR=1)
def pose(**kw):
    p = dict(BASE); p.update(kw); return p
def blend(a, b, k):
    k = ease_in_out(k); out = {}
    for key in a:
        va, vb = a[key], b[key]
        if isinstance(va, tuple): out[key] = (lerp(va[0], vb[0], k), lerp(va[1], vb[1], k))
        elif isinstance(va, (int, float)) and key not in ('elbowL','elbowR','kneeL','kneeR'):
            out[key] = lerp(va, vb, k)
        else: out[key] = vb if k > 0.5 else va
    return out

# ---------- motion library: each f(t, **kw) -> pose, t seconds, continuous ----------
def m_idle(t, expr='happy', look=0.0):
    br = math.sin(t * 2.2)
    return pose(hip_h=330 + br * 6, lean=math.sin(t*1.1)*0.03, squash=1 + br*0.012,
                head_tilt=math.sin(t*0.9)*0.05, expr=expr, look=look,
                handL=(-150 + math.sin(t*2.2)*8, 330 + br*10),
                handR=(150 - math.sin(t*2.2)*8, 330 + br*10))
def _gait(t, speed, stride, lift, arm, lean, hip_base):
    ph = t * speed
    def foot(phase):
        s = math.sin(phase); c = math.cos(phase)
        return (s * stride, max(0.0, c) * lift if s > -0.2 else 0.0)
    # foot trajectory: swing forward lifted, plant backward on ground
    def foot2(phase):
        a = phase % (2*math.pi)
        if a < math.pi:  # swing: back->front in air
            k = a / math.pi
            return (lerp(-stride, stride, ease_in_out(k)), math.sin(k*math.pi) * lift)
        k = (a - math.pi) / math.pi  # stance: front->back on ground
        return (lerp(stride, -stride, k), 0.0)
    fL, fR = foot2(ph), foot2(ph + math.pi)
    bob = abs(math.sin(ph)) * 22
    return pose(hip_h=hip_base + bob, lean=lean + math.sin(ph*2)*0.03,
                squash=1 + math.sin(ph*2)*0.03, head_tilt=math.sin(ph)*0.06,
                footL=fL, footR=fR,
                handL=(math.sin(ph+math.pi)*arm, 360 + abs(math.cos(ph))*30),
                handR=(math.sin(ph)*arm, 360 + abs(math.sin(ph))*30),
                elbowL=-1, elbowR=1, expr='happy')
def m_walk(t): return _gait(t, 7.0, 105, 55, 95, 0.08, 322)
def m_run(t):
    p = _gait(t, 11.0, 150, 105, 150, 0.22, 318)
    p['expr'] = 'happy2'; return p
def m_jump(t, period=0.9):
    k = (t % period) / period
    air = math.sin(k * math.pi)
    squash = 1 - 0.22 * math.exp(-((k-0.02)**2)/0.004) - 0.18 * math.exp(-((k-0.98)**2)/0.004) + 0.10 * air
    return pose(y=air*190, hip_h=330 - (1-air)*30, squash=squash, lean=math.sin(k*math.pi*2)*0.08,
                head_tilt=math.sin(t*7)*0.08, expr='happy2',
                handL=(-170 - air*60, 430 + air*230), handR=(170 + air*60, 430 + air*230),
                footL=(-80 - air*40, air*70), footR=(80 + air*40, air*30))
def m_wave(t, expr='happy'):
    p = m_idle(t, expr)
    p['handR'] = (205 + math.sin(t*11)*55, 690 + math.cos(t*11)*18); p['elbowR'] = 1
    p['head_tilt'] = 0.12 + math.sin(t*3)*0.05; p['hip_h'] += abs(math.sin(t*5.5))*14
    return p
def m_point(t, side=1, expr='happy'):
    p = m_idle(t, expr, look=0.7*side)
    reach = 265 + math.sin(t*4.5)*22
    if side > 0: p['handR'] = (reach, 610 + math.sin(t*4.5)*26)
    else: p['handL'] = (-reach, 610 + math.cos(t*4.5)*26)
    p['lean'] = 0.10*side; p['head_tilt'] = 0.08*side
    p['handL' if side>0 else 'handR'] = (-140*side, 350 + math.sin(t*3)*16)
    return p
def m_clap(t, expr='happy2'):
    p = m_idle(t, expr)
    gap = 26 + abs(math.sin(t*9))*95
    y = 560 + math.sin(t*9)*14
    p['handL'] = (-gap, y); p['handR'] = (gap, y)
    p['hip_h'] += abs(math.sin(t*9))*16; p['head_tilt'] = math.sin(t*4.5)*0.09
    return p
def m_present(t, expr='happy'):
    p = m_idle(t, expr)
    s = math.sin(t*3.4)
    p['handL'] = (-235 + s*28, 520 + math.cos(t*3.4)*46)
    p['handR'] = (235 - s*28, 520 + math.sin(t*3.4+1.2)*46)
    p['lean'] = math.sin(t*1.7)*0.07; p['head_tilt'] = math.sin(t*2.2)*0.09
    p['hip_h'] += abs(math.sin(t*3.4))*13
    return p
def m_dance(t, expr='happy2'):
    ph = t * 6.4
    step = math.sin(ph)
    return pose(x=step*46, hip_h=318 + abs(math.cos(ph))*34, lean=math.sin(ph)*0.17,
                squash=1 + math.sin(ph*2)*0.05, head_tilt=math.sin(ph)*0.16, expr=expr,
                look=math.sin(ph)*0.7,
                handL=(-190 + math.sin(ph)*90, 560 + math.cos(ph)*170),
                handR=(190 + math.cos(ph)*90, 560 + math.sin(ph)*170),
                footL=(-85 + max(0, step)*95, max(0, math.cos(ph))*60),
                footR=(85 - max(0, -step)*95, max(0, -math.cos(ph))*60))
def m_shock(t):
    """kaget mundur: lean back, arms flail, small hops, sweat handled by renderer flag expr"""
    flail = math.sin(t*16)
    return pose(x=-math.sin(min(t*2.2,1.4))*30, hip_h=336 + abs(math.sin(t*8))*20,
                lean=-0.24 + math.sin(t*9)*0.05, squash=1.06, head_tilt=-0.14,
                expr='surprised', look=0.8,
                handL=(-230, 640 + flail*70), handR=(230, 640 - flail*70),
                footL=(-95, abs(math.sin(t*8))*36), footR=(95, abs(math.cos(t*8))*36))
def m_shrug(t, expr='confused'):
    p = m_idle(t, expr)
    up = 0.5 + 0.5*math.sin(t*3.6)
    p['handL'] = (-215, 470 + up*80); p['handR'] = (215, 470 + up*80)
    p['elbowL'], p['elbowR'] = -1, 1
    p['head_tilt'] = math.sin(t*1.8)*0.13; p['hip_h'] += up*12
    return p
def m_think(t):
    p = m_idle(t, 'think', look=0.55)
    p['handR'] = (58, 618 + math.sin(t*2.6)*7); p['elbowR'] = 1
    p['handL'] = (-128, 402); p['head_tilt'] = 0.16 + math.sin(t*1.6)*0.04
    p['lean'] = 0.05
    return p

MOTIONS = dict(idle=m_idle, walk=m_walk, run=m_run, jump=m_jump, wave=m_wave,
               point=m_point, clap=m_clap, present=m_present, dance=m_dance,
               shock=m_shock, shrug=m_shrug, think=m_think)

class Timeline:
    """Sequence of (start, motion_name, kwargs, blend_in_seconds, root_x_fn or None).
    Poses blend smoothly between motions; root x can travel (run-in etc)."""
    def __init__(self, cues): self.cues = sorted(cues)
    def pose_at(self, t):
        cur = self.cues[0]
        for c in self.cues:
            if t >= c[0]: cur = c
            else: break
        idx = self.cues.index(cur)
        name, kw = cur[1], cur[2] or {}
        p = MOTIONS[name](t - cur[0], **kw)
        if cur[4]: p['x'] += cur[4](t)
        blend_in = cur[3]
        if idx > 0 and blend_in > 0 and t - cur[0] < blend_in:
            prev = self.cues[idx-1]
            pp = MOTIONS[prev[1]](t - prev[0], **(prev[2] or {}))
            if prev[4]: pp['x'] += prev[4](t)
            p = blend(pp, p, (t - cur[0]) / blend_in)
        return p

# ---------- character rendering ----------
class Character:
    def __init__(self, shirt='#FF8A3D', hair='spiky', glasses=False, coat=False, shoe='#7A4A21', scale=1.0):
        self.shirt, self.hair, self.glasses, self.coat, self.shoe, self.scale = shirt, hair, glasses, coat, shoe, scale
        self._hair_sway = 0.0; self._hem_sway = 0.0; self._prev_x = None
    def draw(self, img, cx, ground_y, p, t, mouth=0.0, blink=None, flip=1):
        """cx,ground_y screen px. p pose local (y up). flip=-1 mirrors."""
        d = ImageDraw.Draw(img, 'RGBA')
        s = self.scale
        # secondary motion: hair/hem lag behind horizontal velocity
        vx = 0 if self._prev_x is None else (cx + p['x']*s - self._prev_x)
        self._prev_x = cx + p['x']*s
        self._hair_sway = lerp(self._hair_sway, clamp(-vx*0.012, -0.5, 0.5), 0.16)
        self._hem_sway = lerp(self._hem_sway, clamp(-vx*0.02, -26, 26), 0.13)
        def P(pt):  # local -> screen
            return (cx + (p['x'] + pt[0]*flip) * s, ground_y - (p['y'] + pt[1]) * s)
        sq = p['squash']
        hip = (0, p['hip_h'] * sq)
        lean = p['lean']
        torso_len = 235 * (2 - sq) if sq < 1 else 235 * sq
        shoulder_c = (math.sin(lean) * torso_len, hip[1] + math.cos(lean) * torso_len)
        shL = (shoulder_c[0] - 62*math.cos(lean), shoulder_c[1] + 62*math.sin(lean))
        shR = (shoulder_c[0] + 62*math.cos(lean), shoulder_c[1] - 62*math.sin(lean))
        hipL, hipR = (-34, hip[1]), (34, hip[1])
        # legs IK (thigh 175, shin 175)
        for hip_pt, foot, bend in ((hipL, p['footL'], p['kneeL']), (hipR, p['footR'], p['kneeR'])):
            knee, end = ik(hip_pt, foot, 178, 178, bend)
            self._limb(d, P(hip_pt), P(knee), P(end), 25*s)
            ex, ey = P(end)
            d.ellipse([ex-42*s, ey-17*s, ex+52*s, ey+15*s], fill=self.shoe, outline='#222', width=max(2,int(5*s)))
        # torso: shirt/coat rounded shape with swaying hem
        hem = self._hem_sway
        tw = 88 / max(sq, 0.72) ** 0.5
        pts = []
        for (lx, ly) in [(-tw, hip[1]-38), (tw, hip[1]-38), (tw*0.82, shoulder_c[1]+26), (-tw*0.82, shoulder_c[1]+26)]:
            sway = hem if ly < hip[1] else hem*0.25
            pts.append(P((lx + shoulder_c[0]*(ly-hip[1])/max(torso_len,1) + sway, ly)))
        d.polygon(pts, fill='#FFFFFF' if self.coat else self.shirt, outline='#222', width=max(2,int(6*s)))
        if self.coat:
            d.line([P((shoulder_c[0], shoulder_c[1]+20)), P((hem*0.6, hip[1]-34))], fill='#222', width=max(2,int(5*s)))
            d.polygon([P((shoulder_c[0]-34, shoulder_c[1]+24)), P((shoulder_c[0]+34, shoulder_c[1]+24)),
                       P((shoulder_c[0], shoulder_c[1]-58))], fill='#3F8CFF', outline='#222', width=max(2,int(4*s)))
        # arms IK (upper 150, forearm 145)
        for sh, hand, bend in ((shL, p['handL'], p['elbowL']), (shR, p['handR'], p['elbowR'])):
            elbow, end = ik(sh, hand, 152, 148, bend)
            self._limb(d, P(sh), P(elbow), P(end), 23*s)
            ex, ey = P(end); r = 27*s
            d.ellipse([ex-r, ey-r, ex+r, ey+r], fill='#FFFFFF', outline='#222', width=max(2,int(6*s)))
        # head
        head_c = (shoulder_c[0] + math.sin(lean + p['head_tilt'])*118,
                  shoulder_c[1] + math.cos(lean + p['head_tilt'])*118)
        hx, hy = P(head_c); hr = 112*s
        # neck
        d.line([P(shoulder_c), (hx, hy + hr*0.72)], fill='#222', width=max(3,int(24*s)))
        d.ellipse([hx-hr, hy-hr, hx+hr, hy+hr], fill='#FFFFFF', outline='#222', width=max(2,int(7*s)))
        self._hair(d, hx, hy, hr, t)
        self._face(d, hx, hy, hr, p, t, mouth, blink, flip)
        return (hx, hy, hr)
    def _limb(self, d, a, b, c, w):
        for p1, p2 in ((a,b),(b,c)):
            d.line([p1, p2], fill='#222', width=max(3,int(w)))
            for pt in (p1, p2):
                r = w/2; d.ellipse([pt[0]-r, pt[1]-r, pt[0]+r, pt[1]+r], fill='#222')
    def _hair(self, d, hx, hy, hr, t):
        sway = self._hair_sway * hr + math.sin(t*3.1)*4
        if self.hair == 'spiky':
            pts = []
            for i in range(9):
                a = math.pi * (1 - i/8)
                r = hr * (1.16 if i % 2 == 0 else 0.96)
                pts.append((hx + math.cos(a)*r + sway*(i/8), hy - math.sin(a)*r*0.92 - hr*0.06))
            pts += [(hx+hr*0.98, hy-hr*0.34), (hx-hr*0.98, hy-hr*0.34)]
            d.polygon(pts, fill='#1B1B1B')
        elif self.hair == 'side':
            d.pieslice([hx-hr, hy-hr*1.02, hx+hr, hy+hr*0.55], 180, 360, fill='#1B1B1B')
            d.polygon([(hx-hr, hy-hr*0.42), (hx+hr, hy-hr*0.62), (hx+hr, hy-hr*0.30), (hx-hr, hy-hr*0.16)], fill='#1B1B1B')
    def _face(self, d, hx, hy, hr, p, t, mouth, blink, flip):
        expr = p['expr']; look = p['look'] * flip
        if blink is None:
            cyc = t % 3.7
            blink = 1.0 if cyc < 0.11 else 0.0
        eye_y = hy - hr*0.08; eye_dx = hr*0.38; pupil = look * hr*0.13
        for sgn in (-1, 1):
            ex = hx + sgn*eye_dx
            if expr == 'happy2':  # closed laughing arcs
                d.arc([ex-hr*0.17, eye_y-hr*0.13, ex+hr*0.17, eye_y+hr*0.15], 200, 340, fill='#222', width=max(2,int(hr*0.07)))
            elif blink > 0.5:
                d.line([(ex-hr*0.15, eye_y), (ex+hr*0.15, eye_y)], fill='#222', width=max(2,int(hr*0.07)))
            else:
                r = hr*(0.155 if expr == 'surprised' else 0.125)
                d.ellipse([ex-r, eye_y-r*1.18, ex+r, eye_y+r*1.18], fill='#222')
                d.ellipse([ex+pupil-r*0.34, eye_y-r*0.62, ex+pupil+r*0.10, eye_y-r*0.18], fill='#FFF')
            # brows
            by = eye_y - hr*0.34
            if expr == 'surprised': by -= hr*0.10
            if expr == 'think': by += (hr*0.07 if sgn > 0 else -hr*0.03)
            tilt = {'surprised': -0.16, 'think': 0.22}.get(expr, 0.05) * sgn
            d.line([(ex-hr*0.17, by + tilt*hr*0.4), (ex+hr*0.17, by - tilt*hr*0.4)],
                   fill='#222', width=max(2,int(hr*0.075)))
        if self.glasses:
            for sgn in (-1, 1):
                ex = hx + sgn*eye_dx; r = hr*0.30
                d.ellipse([ex-r, eye_y-r, ex+r, eye_y+r], outline='#222', width=max(2,int(hr*0.055)))
            d.line([(hx-eye_dx+hr*0.30, eye_y), (hx+eye_dx-hr*0.30, eye_y)], fill='#222', width=max(2,int(hr*0.05)))
        # cheeks
        for sgn in (-1, 1):
            cx = hx + sgn*hr*0.62; cy = hy + hr*0.30; r = hr*0.17
            d.ellipse([cx-r, cy-r*0.62, cx+r, cy+r*0.62], fill=(255, 150, 130, 110))
        # mouth: lip-sync open amount + expression shape
        my = hy + hr*0.42; open_h = hr * (0.06 + mouth * 0.42)
        if expr == 'surprised':
            r = hr*(0.13 + mouth*0.13)
            d.ellipse([hx-r, my-r*1.25, hx+r, my+r*1.25], fill='#7A2E22', outline='#222', width=max(2,int(hr*0.045)))
        elif expr in ('happy', 'happy2'):
            w = hr*0.40
            d.pieslice([hx-w, my-open_h, hx+w, my+open_h*2.1], 8, 172, fill='#7A2E22', outline='#222', width=max(2,int(hr*0.045)))
            if mouth > 0.25:
                d.pieslice([hx-w*0.62, my+open_h*0.7, hx+w*0.62, my+open_h*2.0], 8, 172, fill='#E56B6B')
        elif expr == 'think':
            d.line([(hx-hr*0.16, my+hr*0.05), (hx+hr*0.20, my-hr*0.03)], fill='#222', width=max(2,int(hr*0.07)))
        elif expr == 'confused':
            pts = [(hx-hr*0.26+ i*hr*0.13, my + (hr*0.07 if i%2 else -hr*0.02)) for i in range(5)]
            d.line(pts, fill='#222', width=max(2,int(hr*0.065)))
        else:
            d.arc([hx-hr*0.3, my-hr*0.2, hx+hr*0.3, my+hr*0.24], 15, 165, fill='#222', width=max(2,int(hr*0.07)))
