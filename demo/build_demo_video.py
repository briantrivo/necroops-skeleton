"""Render a crisp 1920x1080 <2-minute narrated demo video for NecroOps Skeleton (Kiroween 2026)."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from server import create_server  # noqa: E402

DEMO_DIR = ROOT / "demo"
FRAMES_DIR = DEMO_DIR / "frames"
AUDIO_DIR = DEMO_DIR / "audio"
OUTPUT_MP4 = DEMO_DIR / "kiroween_demo_1080p.mp4"
VOICE = "en-US-AndrewNeural"
W, H = 1920, 1080

SCENES = [
    {
        "id": "01_sre",
        "tag": "01 / 04  •  KIROWEEN 2026 SKELETON CREW  •  APP 1: SPECTEROPS SRE",
        "title": "One Lean Skeleton Kernel Morphing Into 3 Distinct Applications",
        "subtitle": "App 1 (SpecterOps SRE): Blocks 5xx storms & OOMKilled crashes with automatic remediation.",
        "narration": (
            "Engineering teams keep rebuilding the same policy engine, risk scoring, and MCP plumbing. "
            "Meet NecroOps Skeleton, built with Kiro spec-driven development for Kiroween 2026. "
            "From one zero-dependency kernel, swapping a single JSON manifest morphs the runtime into three distinct apps. "
            "First, SpecterOps SRE catches P99 latency breaches and blocks fatal OOMKilled crashes in real time."
        ),
    },
    {
        "id": "02_finops",
        "tag": "02 / 04  •  HOT-SWAPPING MANIFEST  •  APP 2: PHANTOMLEDGER FINOPS",
        "title": "Instant Morph to PhantomLedger FinOps — Blocking Unlisted Drainers",
        "subtitle": "App 2 (PhantomLedger FinOps): Enforces per-TX spend caps, vendor allowlists & burn velocity.",
        "narration": (
            "With one click, the exact same skeleton morphs into PhantomLedger FinOps. "
            "It approves legitimate AWS cloud invoices, flags elevated hourly burn velocity, "
            "and blocks rogue unlisted drainers attempting to exfiltrate four hundred twenty dollars."
        ),
    },
    {
        "id": "03_secops",
        "tag": "03 / 04  •  SECURITY AUDIT  •  APP 3: CRYPTWATCH SECAUDIT",
        "title": "Instant Morph to CryptWatch SecAudit — Stopping Prompt Injections & Key Leaks",
        "subtitle": "App 3 (CryptWatch SecAudit): Detects jailbreaks & leaked AWS credentials with SHA-256 audit proof.",
        "narration": (
            "Switching manifests again turns the skeleton into CryptWatch SecAudit. "
            "It passes benign customer queries, warns on oversized payloads, and blocks combined prompt-injection "
            "and AWS credential leak attempts, recording every verdict in a cross-app SHA-256 audit ledger."
        ),
    },
    {
        "id": "04_kiro",
        "tag": "04 / 04  •  BUILT WITH .KIRO SPECS, STEERING, HOOKS & STDIO MCP",
        "title": "Zero Dependencies • 7/7 Passing Tests • Live Browser Sandbox",
        "subtitle": "github.com/briantrivo/necroops-skeleton  •  briantrivo.github.io/necroops-skeleton",
        "narration": (
            "NecroOps Skeleton ships with EARS specs, steering docs, automated Kiro hooks, a native stdio MCP server, "
            "and seven passing automated tests. Try all three morphed apps live at briantrivo.github.io/necroops-skeleton!"
        ),
    },
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def capture_shots(base_url: str) -> dict[str, Path]:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    shots: dict[str, Path] = {}
    with sync_playwright() as p:
        browser = None
        for ch in ("chrome", "msedge", None):
            try:
                browser = p.chromium.launch(headless=True, **({"channel": ch} if ch else {}))
                break
            except Exception:
                continue
        if browser is None:
            raise RuntimeError("No Chromium/Chrome/Edge browser found.")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.25)
        page.goto(base_url, wait_until="networkidle")
        page.wait_for_timeout(800)

        # App 1: SpecterOps SRE
        page.locator("button.sim-btn").nth(0).click()
        page.wait_for_timeout(400)
        page.locator("button.sim-btn").nth(1).click()
        page.wait_for_timeout(400)
        page.locator("button.sim-btn").nth(2).click()
        page.wait_for_timeout(500)
        p1 = FRAMES_DIR / "raw_01_sre.png"
        page.screenshot(path=str(p1))
        shots["01_sre"] = p1

        # App 2: PhantomLedger FinOps
        page.locator("button.pack-tab").nth(1).click()
        page.wait_for_timeout(500)
        page.locator("button.sim-btn").nth(0).click()
        page.wait_for_timeout(400)
        page.locator("button.sim-btn").nth(2).click()
        page.wait_for_timeout(500)
        p2 = FRAMES_DIR / "raw_02_finops.png"
        page.screenshot(path=str(p2))
        shots["02_finops"] = p2

        # App 3: CryptWatch SecAudit
        page.locator("button.pack-tab").nth(2).click()
        page.wait_for_timeout(500)
        page.locator("button.sim-btn").nth(0).click()
        page.wait_for_timeout(400)
        page.locator("button.sim-btn").nth(2).click()
        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 260)")
        page.wait_for_timeout(400)
        p3 = FRAMES_DIR / "raw_03_secops.png"
        page.screenshot(path=str(p3))
        shots["03_secops"] = p3

        browser.close()
    return shots


def compose_slide(sc: dict[str, str], shot_path: Path | None, out_path: Path) -> None:
    img = Image.new("RGB", (W, H), (7, 8, 15))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 118], fill=(17, 19, 34))
    draw.line([0, 118, W, 118], fill=(38, 41, 68), width=2)

    f_tag = load_font(20, bold=True)
    f_title = load_font(34, bold=True)
    f_sub = load_font(22, bold=False)
    f_big = load_font(46, bold=True)
    f_med = load_font(27, bold=True)
    f_mono = load_font(23, bold=False)

    draw.text((54, 18), sc["tag"], fill=(255, 123, 0), font=f_tag)
    draw.text((54, 52), sc["title"], fill=(241, 245, 249), font=f_title)

    if shot_path and shot_path.exists():
        shot = Image.open(shot_path).convert("RGB")
        max_w, max_h = W - 108, H - 252
        scale = min(max_w / shot.width, max_h / shot.height)
        nw, nh = int(shot.width * scale), int(shot.height * scale)
        resized = shot.resize((nw, nh), Image.Resampling.LANCZOS)
        x0, y0 = (W - nw) // 2, 136 + (max_h - nh) // 2
        draw.rounded_rectangle([x0 - 4, y0 - 4, x0 + nw + 4, y0 + nh + 4], radius=14, outline=(255, 123, 0), width=3)
        img.paste(resized, (x0, y0))
    else:
        draw.rounded_rectangle([80, 160, W - 80, H - 140], radius=24, fill=(17, 19, 34), outline=(38, 41, 68), width=3)
        draw.text((130, 205), "NecroOps Skeleton — Built With Kiro for Kiroween 2026", fill=(20, 241, 149), font=f_big)
        bullets = [
            "1. True Skeleton Polymorphism: 1 Kernel (core/skeleton_engine.py) -> 3 Distinct Apps",
            "2. .kiro/specs/ (EARS requirements, design, tasks) + .kiro/steering/ + .kiro/hooks/",
            "3. Native Stdio MCP Server (mcp/necroops_mcp.py) Configured in .kiro/settings/mcp.json",
            "4. Zero External Python Dependencies  •  7 / 7 Unit, HTTP E2E & MCP Tests PASSED",
            "5. Live Interactive Sandbox on GitHub Pages (Zero Setup)",
        ]
        y = 305
        for b in bullets:
            draw.rounded_rectangle([130, y, W - 130, y + 66], radius=12, fill=(11, 13, 24), outline=(52, 56, 92), width=2)
            draw.text((158, y + 17), b, fill=(238, 242, 255), font=f_med)
            y += 84
        draw.rounded_rectangle([130, 748, W - 130, 888], radius=16, fill=(28, 16, 12), outline=(255, 123, 0), width=3)
        draw.text((160, 772), "GitHub Repo:   https://github.com/briantrivo/necroops-skeleton", fill=(241, 245, 249), font=f_mono)
        draw.text((160, 822), "Live Sandbox:  https://briantrivo.github.io/necroops-skeleton/", fill=(20, 241, 149), font=f_mono)

    draw.rectangle([0, H - 96, W, H], fill=(12, 14, 24))
    draw.line([0, H - 96, W, H - 96], fill=(38, 41, 68), width=2)
    draw.text((54, H - 64), sc["subtitle"], fill=(215, 224, 248), font=f_sub)
    img.save(out_path)


async def gen_audio() -> dict[str, Path]:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}
    for sc in SCENES:
        mp3 = AUDIO_DIR / f"{sc['id']}.mp3"
        await edge_tts.Communicate(sc["narration"], VOICE, rate="+3%").save(str(mp3))
        out[sc["id"]] = mp3
    return out


def probe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def render(slides: dict[str, Path], audios: dict[str, Path]) -> float:
    segs: list[Path] = []
    for sc in SCENES:
        sid = sc["id"]
        dur = probe_dur(audios[sid]) + 0.65
        seg = FRAMES_DIR / f"seg_{sid}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loop", "1", "-i", str(slides[sid]), "-i", str(audios[sid]),
                "-c:v", "libx264", "-tune", "stillimage", "-r", "30", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-shortest", str(seg),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        segs.append(seg)
    concat = FRAMES_DIR / "concat.txt"
    concat.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(OUTPUT_MP4)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return round(probe_dur(OUTPUT_MP4), 2)


def main() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    srv = create_server("127.0.0.1", 0)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    time.sleep(0.4)
    try:
        shots = capture_shots(f"http://127.0.0.1:{port}")
    finally:
        srv.shutdown()
        srv.server_close()

    slides = {}
    for sc in SCENES:
        p = FRAMES_DIR / f"slide_{sc['id']}.png"
        compose_slide(sc, shots.get(sc["id"]), p)
        slides[sc["id"]] = p

    audios = asyncio.run(gen_audio())
    total = render(slides, audios)
    print(json.dumps({"output": str(OUTPUT_MP4), "duration_sec": total, "size_mb": round(OUTPUT_MP4.stat().st_size / 1048576, 2)}, indent=2))


if __name__ == "__main__":
    main()
