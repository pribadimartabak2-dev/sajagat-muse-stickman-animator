import pathlib
"""Cek kesiapan SAJAGAT-STICKMAN-ANIMATOR: Python, Pillow, numpy, ffmpeg, font.
Jalankan: python3 scripts/preflight.py   (exit 0 = siap render)"""
import importlib, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ok = True
def check(name, good, hint=""):
    global ok
    print(("OK   " if good else "GAGAL") + f"  {name}" + (f"  -> {hint}" if hint and not good else ""))
    ok = ok and good

check(f"Python {sys.version.split()[0]} (>=3.9)", sys.version_info >= (3, 9),
      "pasang Python 3.9+ dari kanal resmi")
for mod, pip in [("PIL", "Pillow"), ("numpy", "numpy")]:
    try:
        m = importlib.import_module(mod)
        check(f"{pip} {getattr(m, '__version__', '?')}", True)
    except ImportError:
        check(pip, False, f"pip install {pip}")
for tool in ("ffmpeg", "ffprobe"):
    check(tool, shutil.which(tool) is not None, "pasang FFmpeg (perlu libx264 + AAC)")
if shutil.which("ffmpeg"):
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"],
                         capture_output=True, text=True).stdout
    check("encoder libx264 + aac", "libx264" in enc and " aac" in enc,
          "pakai build FFmpeg yang menyediakan libx264 dan AAC")
font_candidates = [ROOT / "assets" / "DejaVuSans-Bold.ttf", pathlib.Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
check("font bold (assets atau sistem)", any(f.exists() for f in font_candidates), "pasang fonts-dejavu-core atau taruh DejaVuSans-Bold.ttf di assets/")
emoji = Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
print(("OK   " if emoji.exists() else "INFO ") +
      "  font emoji Noto Color Emoji" +
      ("" if emoji.exists() else " tidak ada: ikon emoji diganti bintang vektor, video tetap jalan"))
tts = Path("/opt/hatch/bin/tts")
print(("OK   " if tts.exists() else "INFO ") +
      "  tts native avocado Muse" +
      ("" if tts.exists() else " tidak ditemukan di path ini: cari CLI tts di kamar Muse kamu, jangan pakai Gemini"))
for f in ("scripts/rig.py", "scripts/render_episode.py", "projects/kuku-cula-gading.json"):
    check(f, (ROOT / f).exists(), "ekstrak ulang ZIP kit")
print("\nSIAP RENDER" if ok else "\nBELUM SIAP: perbaiki yang GAGAL di atas, lalu jalankan lagi.")
sys.exit(0 if ok else 1)
