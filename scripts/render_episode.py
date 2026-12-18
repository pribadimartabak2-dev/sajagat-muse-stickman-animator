"""SAJAGAT-STICKMAN-ANIMATOR — render episode stickman dari file proyek JSON.

Pemakaian:
  python3 scripts/render_episode.py projects/kuku-cula-gading.json voice.wav out.mp4 [poster.jpg]

Suara dibuat terpisah dengan suara native avocado Muse (bukan Gemini), contoh:
  /opt/hatch/bin/tts speak --voice avocado_v2:vg_id_m44 --language id \
      --output voice.mp3 --text-stdin   (naskah lewat stdin)
  ffmpeg -y -i voice.mp3 voice.wav

Format proyek: lihat docs/FORMAT-PROYEK.md. Bila "start"/"end" adegan kosong,
batas kalimat dicari otomatis dari jeda suara (silencedetect); bila gagal,
waktu dibagi menurut panjang kalimat.
"""
import json, math, os, re, subprocess, sys, wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rig import Character, Timeline, ease_out, ease_out_back, lerp, clamp

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parent.parent

def find_font(env, candidates):
    if os.environ.get(env) and Path(os.environ[env]).exists():
        return os.environ[env]
    for c in candidates:
        if Path(c).exists():
            return c
    return None

FONT = find_font("SAJAGAT_FONT", [
    str(ROOT / "assets" / "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
])
EMOJI = find_font("SAJAGAT_EMOJI_FONT", [
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf",
])

_emoji_cache = {}
def emoji_img(ch, size):
    if not EMOJI:
        return None
    key = (ch, size)
    if key not in _emoji_cache:
        try:
            f = ImageFont.truetype(EMOJI, 109)
            im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((18, 18), ch, font=f, embedded_color=True)
            _emoji_cache[key] = im.resize((size, size), Image.LANCZOS)
        except Exception:
            _emoji_cache[key] = None
    return _emoji_cache[key]

def gradient(top, bottom):
    a = np.array(top, float); b = np.array(bottom, float)
    col = (a[None, :] + (b - a)[None, :] * np.linspace(0, 1, H)[:, None]).astype(np.uint8)
    return Image.fromarray(np.repeat(col[:, None, :], W, axis=1))

BG_CACHE = {}
def background(kind, t, board_lines):
    if kind not in BG_CACHE:
        if kind == "outdoor": BG_CACHE[kind] = gradient((135, 206, 250), (220, 245, 255))
        elif kind == "lab": BG_CACHE[kind] = gradient((253, 235, 211), (250, 220, 190))
        else: BG_CACHE[kind] = gradient((255, 227, 194), (255, 179, 122))
    img = BG_CACHE[kind].copy(); d = ImageDraw.Draw(img, "RGBA")
    if kind == "outdoor":
        d.ellipse([W-230, 60, W-60, 230], fill="#FFD60A", outline="#E8A90C", width=6)
        for cx, cy, sp in [(220, 180, 14), (620, 120, 9), (880, 300, 17)]:
            x = (cx + t*sp) % (W+320) - 160
            for dx, dy, r in [(0,0,62),(-58,16,44),(58,16,48)]:
                d.ellipse([x+dx-r, cy+dy-r*0.62, x+dx+r, cy+dy+r*0.62], fill=(255,255,255,235))
        d.rectangle([0, 1330, W, H], fill="#58B368")
        d.rectangle([0, 1330, W, 1362], fill="#3E9153")
        for tx in (90, 950):
            d.rectangle([tx-17, 1010, tx+17, 1345], fill="#7A4A21")
            for dx, dy, r in [(0,-90,128),(-88,10,92),(88,10,92)]:
                d.ellipse([tx+dx-r, 1010+dy-r, tx+dx+r, 1010+dy+r], fill="#2E8B47", outline="#1F6B34", width=5)
        for fx in range(30, W, 130):
            d.rectangle([fx, 1246, fx+20, 1352], fill="#B07B45", outline="#7A4A21", width=3)
        d.rectangle([0, 1278, W, 1298], fill="#B07B45")
    elif kind == "lab":
        d.rounded_rectangle([70, 150, 1010, 760], 26, fill="#23493C", outline="#7A4A21", width=14)
        f = ImageFont.truetype(FONT, 92)
        for i, txt in enumerate(board_lines[:2]):
            d.text((150, 250 + i*150), txt, font=f, fill=(255,255,255,220 - i*70))
        d.rectangle([0, 1330, W, H], fill="#C9CDD6")
        d.rectangle([0, 1180, W, 1330], fill="#8A5A33")
        for i, (fx, col) in enumerate([(150, "#FF8FB2"), (860, "#7AC7FF")]):
            bob = math.sin(t*2.4 + i*2)*6
            d.polygon([(fx-58, 1180+bob), (fx+58, 1180+bob), (fx+24, 1030+bob), (fx-24, 1030+bob)],
                      fill=col, outline="#445", width=5)
            d.rectangle([fx-24, 960+bob, fx+24, 1032+bob], fill="#DFF3FF", outline="#445", width=5)
    else:
        d.ellipse([-220, 1250, W+220, 2050], fill="#FFF3E4", outline="#E89B5A", width=8)
        for i in range(14):
            a = i / 14 * math.pi * 2 + t * 0.25
            x, y = W/2 + math.cos(a)*470, 620 + math.sin(a)*430
            r = 13 + 8*math.sin(t*3 + i)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255,255,255,150))
    return img

def draw_tag(img, text, color, k):
    if k <= 0 or not text: return
    d = ImageDraw.Draw(img, "RGBA")
    size = int(64 * ease_out_back(k))
    if size < 8: return
    f = ImageFont.truetype(FONT, size)
    while d.textlength(text, font=f) > W - 180 and size > 30:
        size -= 4; f = ImageFont.truetype(FONT, size)
    tw = d.textlength(text, font=f)
    x, y = (W - tw)/2, 92
    d.rounded_rectangle([x-36, y-20, x+tw+36, y+size+30], 34, fill=color, outline="#222", width=6)
    d.text((x, y), text, font=f, fill="#FFF", stroke_width=2, stroke_fill="#222")

def draw_icon(img, ch, cx, cy, r, t, pop):
    if pop <= 0 or not ch: return
    d = ImageDraw.Draw(img, "RGBA")
    rr = r * ease_out_back(pop) * (1 + math.sin(t*4.2)*0.035)
    cy = cy + math.sin(t*3.6)*17
    d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], fill="#FFFFFF", outline="#222", width=8)
    size = int(rr*1.5)
    if size > 10:
        e = emoji_img(ch, size)
        if e is not None:
            img.paste(e, (int(cx-size/2), int(cy-size/2)), e)
        else:  # tanpa font emoji: bintang sederhana, bukan kotak kosong
            pts = []
            for i in range(10):
                ang = -math.pi/2 + i*math.pi/5
                rad = rr*0.62 if i % 2 == 0 else rr*0.27
                pts.append((cx + math.cos(ang)*rad, cy + math.sin(ang)*rad))
            d.polygon(pts, fill="#FFD60A", outline="#222")

def draw_caption(img, scene, t):
    words = scene["line"].replace(",", "").replace(".", "").split()
    start, end = scene["start"], scene["end"]
    weights = [len(w)+2 for w in words]; total = sum(weights)
    acc, cur = start, 0
    for i, w in enumerate(weights):
        dur = (end-start) * w/total
        if t >= acc: cur = i
        acc += dur
    f = ImageFont.truetype(FONT, 76); d = ImageDraw.Draw(img, "RGBA")
    lines, cur_line = [], []
    for i, w in enumerate(words):
        test = " ".join(x[1] for x in cur_line + [(i, w)])
        if d.textlength(test, font=f) > W-130 and cur_line:
            lines.append(cur_line); cur_line = [(i, w)]
        else: cur_line.append((i, w))
    lines.append(cur_line)
    y = 1565
    for ln in lines[:3]:
        widths = [d.textlength(w, font=f) for _, w in ln]
        x = (W - (sum(widths) + 22*(len(ln)-1))) / 2
        for (i, w), ww in zip(ln, widths):
            col = "#FF8A3D" if i == cur else "#FFFFFF"
            d.text((x, y), w, font=f, fill=col, stroke_width=9, stroke_fill="#1B1B1B")
            x += ww + 22
        y += 96

def wav_info(path):
    with wave.open(path) as wf:
        sr, n, ch = wf.getframerate(), wf.getnframes(), wf.getnchannels()
        data = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(float) / 32768
        if ch == 2: data = data[::2]
    return sr, n / sr, data

def amp_track(data, sr, dur):
    per = int(sr / FPS); amps = []
    for i in range(int(dur*FPS)+2):
        seg = data[i*per:(i+1)*per]
        amps.append(float(np.sqrt(np.mean(seg**2))) if len(seg) else 0.0)
    amps = np.convolve(np.array(amps), np.ones(3)/3, mode="same")
    return np.clip(amps * 4.2, 0, 1)

def detect_starts(voice, n_lines, voice_dur):
    """Cari awal kalimat dari jeda hening. Kembalikan list start atau None."""
    try:
        out = subprocess.run(
            ["ffmpeg", "-i", voice, "-af", "silencedetect=noise=-35dB:d=0.22",
             "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
    except Exception:
        return None
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    starts_sil = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    starts = [0.0] + [e for e in ends if 0.3 < e < voice_dur - 0.3]
    if len(starts) < n_lines:
        return None
    if len(starts) > n_lines:  # ambil jeda terpanjang sebagai pemisah kalimat
        gaps = []
        for s in starts[1:]:
            prev = max([x for x in starts_sil if x < s], default=s)
            gaps.append((s - prev, s))
        keep = sorted(s for _, s in sorted(gaps, reverse=True)[:n_lines-1])
        starts = [0.0] + keep
    return starts

def fill_timing(scenes, voice, voice_dur, tail):
    if all("start" in s and "end" in s for s in scenes):
        return
    starts = detect_starts(voice, len(scenes), voice_dur)
    if starts:
        print("timing: batas kalimat dari silencedetect", [round(s,2) for s in starts])
    else:
        weights = [len(s["line"]) + 8 for s in scenes]
        total = sum(weights); starts, acc = [], 0.0
        for w in weights:
            starts.append(acc); acc += voice_dur * w / total
        print("timing: dibagi menurut panjang kalimat", [round(s,2) for s in starts])
    for i, s in enumerate(scenes):
        s["start"] = starts[i]
        nxt = starts[i+1] if i + 1 < len(scenes) else voice_dur
        s["end"] = max(s["start"] + 0.4, nxt - 0.32)

def const(v): return lambda t: v
def travel(x0, x1, t0, t1):
    return lambda t: lerp(x0, x1, ease_out(clamp((t-t0)/(t1-t0))))

def build_timeline(cues):
    out = []
    for c in cues:
        root = c.get("root", {"const": -60})
        if "travel" in root:
            x0, x1, t0, t1 = root["travel"]
            fn = travel(x0, x1, t0, t1)
        else:
            fn = const(root.get("const", -60))
        out.append((float(c["t"]), c["motion"], c.get("kwargs", {}),
                    float(c.get("blend", 0.3)), fn))
    return Timeline(out)

def main():
    if len(sys.argv) < 4:
        print(__doc__); return 2
    proj_path, voice, out = sys.argv[1], sys.argv[2], sys.argv[3]
    poster = sys.argv[4] if len(sys.argv) > 4 else None
    if not FONT:
        print("ERROR: font bold tidak ditemukan. Jalankan scripts/preflight.py"); return 1
    proj = json.loads(Path(proj_path).read_text(encoding="utf-8"))
    scenes = proj["scenes"]
    handle = proj.get("handle", "@SAJAGAT-RAYA")
    board = proj.get("board_lines", [])
    tail = float(proj.get("tail_seconds", 1.6))
    sr, voice_dur, data = wav_info(voice)
    fill_timing(scenes, voice, voice_dur, tail)
    dur = float(proj.get("duration") or (scenes[-1]["end"] + tail))
    amps = amp_track(data, sr, dur)
    nar = Character(shirt="#FF8A3D", hair="spiky", scale=0.92)
    doc = Character(shirt="#FFFFFF", hair="side", glasses=True, coat=True, scale=0.88)
    nar_tl = build_timeline(proj["timelines"]["narrator"])
    doc_cues = proj["timelines"].get("doctor", [])
    doc_tl = build_timeline(doc_cues) if doc_cues else None
    doc_from = float(proj.get("doctor_from", doc_cues[0]["t"] if doc_cues else 1e9))
    poster_t = float(proj.get("poster_at", 1.35))

    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", voice, "-filter_complex", "[1:a]apad[a]", "-map", "0:v", "-map", "[a]",
         "-t", str(dur), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    total = int(dur * FPS)
    for fi in range(total):
        t = fi / FPS
        idx = 0
        for i, s in enumerate(scenes):
            if t >= s["start"]: idx = i
        scene = scenes[idx]
        img = background(scene.get("bg", "studio"), t, board)
        d = ImageDraw.Draw(img, "RGBA")
        hf = ImageFont.truetype(FONT, 44)
        d.text((42, 36), handle, font=hf, fill=(27,27,27,190))
        pop = clamp((t - scene["start"]) / 0.45)
        icons = scene.get("icons") or ([scene["icon"]] if scene.get("icon") else [])
        if len(icons) == 1:
            draw_icon(img, icons[0], 790, 500, 168, t, pop)
        elif len(icons) >= 2:
            spots = [(225, 470, 128), (540, 390, 142), (855, 470, 128), (300, 480, 120), (780, 480, 120)]
            for j, ch in enumerate(icons[:5]):
                cx, cy, r = spots[j] if len(icons) != 2 else spots[3+j]
                draw_icon(img, ch, cx, cy, r, t + j*0.7, clamp(pop*1.2 - j*0.15))
        draw_tag(img, scene.get("tag", ""), scene.get("tag_color", "#FF8A3D"), pop)
        mouth = float(amps[min(fi, len(amps)-1)])
        speaker = scene.get("speaker", 0)
        ground = 1445
        if doc_tl and t >= doc_from:
            doc.draw(img, W/2, ground, doc_tl.pose_at(t), t,
                     mouth=mouth if speaker == 1 else 0.0)
        nar.draw(img, W/2, ground, nar_tl.pose_at(t), t,
                 mouth=mouth if speaker == 0 else 0.0)
        if t <= scene["end"] + 0.25:
            draw_caption(img, scene, t)
        if poster and abs(t - poster_t) < 1/(2*FPS):
            img.save(poster, quality=92)
        proc.stdin.write(img.tobytes())
        if fi % 150 == 0: print(f"frame {fi}/{total}", flush=True)
    proc.stdin.close(); proc.wait()
    print("done", out, "durasi", round(dur, 2), "ffmpeg exit", proc.returncode)
    return proc.returncode

if __name__ == "__main__":
    sys.exit(main())
