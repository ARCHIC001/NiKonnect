#!/usr/bin/env python3
"""Generate 7 cohesive 9:16 (1080x1920) Xiaohongshu promotional posters for NiKonnect v2.0.0."""

from __future__ import annotations

import functools
import http.server
import math
import os
import shutil
import socketserver
import struct
import subprocess
import sys
import threading
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
POSTERS_DIR = ROOT_DIR / "docs" / "posters"
HTML_DIR = POSTERS_DIR / "html"
EDGE_BIN = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def verify_png_dimensions(png_path: Path, expected_w: int = 1080, expected_h: int = 1920) -> tuple[int, int]:
    data = png_path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{png_path.name} is not a valid PNG")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (expected_w, expected_h):
        raise ValueError(f"{png_path.name} expected {expected_w}x{expected_h}, got {w}x{h}")
    return w, h


def build_reticle_svg(size: int = 920, opacity: float = 0.9, show_coating: bool = True) -> str:
    """Builds the concentric optical reticle + subtle lens-coating halo."""
    cx = cy = size / 2
    r_outer = size * 0.455
    r_mid = size * 0.365
    r_inner = size * 0.278

    ticks: list[str] = []
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        is_cardinal = deg % 90 == 0
        is_major = deg % 30 == 0
        t_len = 16 if is_cardinal else (10 if is_major else 5)
        sw = 1.6 if is_cardinal else (1.1 if is_major else 0.7)
        alpha = 0.42 if is_cardinal else (0.28 if is_major else 0.14)
        x1 = cx + (r_outer - t_len / 2) * math.cos(rad)
        y1 = cy + (r_outer - t_len / 2) * math.sin(rad)
        x2 = cx + (r_outer + t_len / 2) * math.cos(rad)
        y2 = cy + (r_outer + t_len / 2) * math.sin(rad)
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#E6BE4E" stroke-opacity="{alpha}" stroke-width="{sw}"/>'
        )

    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        is_major = deg % 90 == 0
        t_len = 11 if is_major else 5
        x1 = cx + (r_mid - t_len) * math.cos(rad)
        y1 = cy + (r_mid - t_len) * math.sin(rad)
        x2 = cx + r_mid * math.cos(rad)
        y2 = cy + r_mid * math.sin(rad)
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#E6BE4E" stroke-opacity="{"0.34" if is_major else "0.16"}" stroke-width="1.1"/>'
        )

    brackets: list[str] = []
    b_r = r_mid * 0.89
    arm = 22
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        bx = cx + sx * b_r * 0.7071
        by = cy + sy * b_r * 0.7071
        brackets.append(
            f'<path d="M {bx - sx * arm:.1f} {by:.1f} L {bx:.1f} {by:.1f} L {bx:.1f} {by - sy * arm:.1f}" '
            f'fill="none" stroke="#E6BE4E" stroke-opacity="0.34" stroke-width="1.5" stroke-linecap="round"/>'
        )

    coating_svg = ""
    if show_coating:
        coating_svg = f"""
        <defs>
          <radialGradient id="amberHalo" cx="50%" cy="48%" r="50%">
            <stop offset="0%" stop-color="#E6BE4E" stop-opacity="0.16"/>
            <stop offset="48%" stop-color="#C99D2E" stop-opacity="0.06"/>
            <stop offset="100%" stop-color="#090A0F" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="lensCoating" x1="15%" y1="15%" x2="85%" y2="85%">
            <stop offset="0%" stop-color="#E6BE4E" stop-opacity="0.38"/>
            <stop offset="32%" stop-color="#34C77B" stop-opacity="0.22"/>
            <stop offset="68%" stop-color="#8FB4E6" stop-opacity="0.28"/>
            <stop offset="100%" stop-color="#E55366" stop-opacity="0.22"/>
          </linearGradient>
        </defs>
        <circle cx="{cx}" cy="{cy}" r="{size * 0.49:.1f}" fill="url(#amberHalo)"/>
        <circle cx="{cx}" cy="{cy}" r="{r_inner:.1f}" fill="none" stroke="url(#lensCoating)" stroke-width="1.8"/>
        """

    return f"""
    <svg class="reticle-svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" style="opacity: {opacity}">
      {coating_svg}
      <circle cx="{cx}" cy="{cy}" r="{r_outer:.1f}" fill="none" stroke="#E6BE4E" stroke-opacity="0.16" stroke-width="1"/>
      <circle cx="{cx}" cy="{cy}" r="{r_mid:.1f}" fill="none" stroke="#E6BE4E" stroke-opacity="0.22" stroke-width="1"/>
      <circle cx="{cx}" cy="{cy}" r="{r_inner * 0.72:.1f}" fill="none" stroke="#9AA1B2" stroke-opacity="0.10" stroke-width="1" stroke-dasharray="4 6"/>
      {''.join(ticks)}
      {''.join(brackets)}
    </svg>
    """


def phone_mockup(
    screenshot_rel: str,
    width_px: int,
    extra_class: str = "",
    style_attr: str = "",
) -> str:
    """Renders a sleek titanium dark phone frame cleanly cropping status & 3-button nav bars."""
    return f"""
    <div class="phone-frame {extra_class}" style="width: {width_px}px;{style_attr}">
      <div class="phone-speaker"></div>
      <div class="phone-screen">
        <img src="/{screenshot_rel}" alt="NiKonnect UI"/>
        <div class="phone-gesture-bar"></div>
        <div class="phone-glass-sheen"></div>
      </div>
    </div>
    """


def base_styles() -> str:
    return """
    @font-face {
      font-family: 'Jura';
      src: url('/app/src/main/res/font/jura_wght.ttf') format('truetype');
      font-weight: 300 700;
      font-style: normal;
    }
    @font-face {
      font-family: 'BarlowSC';
      src: url('/app/src/main/res/font/barlow_sc_regular.ttf') format('truetype');
      font-weight: 400;
      font-style: normal;
    }
    @font-face {
      font-family: 'BarlowSC';
      src: url('/app/src/main/res/font/barlow_sc_medium.ttf') format('truetype');
      font-weight: 500;
      font-style: normal;
    }
    @font-face {
      font-family: 'BarlowSC';
      src: url('/app/src/main/res/font/barlow_sc_semibold.ttf') format('truetype');
      font-weight: 600;
      font-style: normal;
    }
    @font-face {
      font-family: 'BarlowSC';
      src: url('/app/src/main/res/font/barlow_sc_bold.ttf') format('truetype');
      font-weight: 700;
      font-style: normal;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #06070A;
      color: #F5F6F8;
      font-family: 'BarlowSC', 'PingFang SC', 'Hiragino Sans GB', -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
      font-variant-numeric: tabular-nums;
    }

    .poster {
      position: relative;
      width: 1080px;
      height: 1920px;
      padding: 58px 64px 52px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      background:
        radial-gradient(ellipse 900px 680px at 50% 42%, rgba(230, 190, 78, 0.085), transparent 68%),
        radial-gradient(ellipse 760px 600px at 82% 24%, rgba(122, 153, 194, 0.08), transparent 65%),
        linear-gradient(180deg, #0D1017 0%, #090A0F 48%, #06070A 100%);
      overflow: hidden;
    }

    .poster::before {
      content: '';
      position: absolute;
      inset: 22px;
      border-radius: 34px;
      border: 1px solid rgba(255, 255, 255, 0.045);
      pointer-events: none;
      z-index: 1;
    }

    .bg-reticle-wrap {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
      z-index: 0;
    }

    .bg-reticle-wrap .reticle-svg {
      display: block;
    }

    .topbar, .hero-head, .stage, .bottom-area, .footerbar {
      position: relative;
      z-index: 2;
    }

    /* Top Brand Bar */
    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 44px;
    }

    .brand-lockup {
      display: flex;
      align-items: center;
      gap: 13px;
    }

    .brand-icon-thumb {
      width: 34px;
      height: 34px;
      border-radius: 9px;
      border: 1px solid rgba(255, 255, 255, 0.16);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.55);
      object-fit: cover;
    }

    .brand-dot {
      width: 11px;
      height: 11px;
      border-radius: 50%;
      background: linear-gradient(135deg, #E6BE4E, #C99D2E);
      box-shadow: 0 0 14px rgba(230, 190, 78, 0.65);
    }

    .brand-wordmark {
      font-family: 'Jura', 'BarlowSC', sans-serif;
      font-size: 29px;
      font-weight: 700;
      letter-spacing: 0.6px;
      color: #F5F6F8;
      line-height: 1;
    }

    .brand-wordmark .ni {
      color: #E6BE4E;
    }

    .top-meta {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .pill-gold {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 18px;
      border-radius: 999px;
      background: rgba(230, 190, 78, 0.11);
      border: 1px solid rgba(230, 190, 78, 0.42);
      color: #E6BE4E;
      font-size: 18px;
      font-weight: 600;
      letter-spacing: 0.6px;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);
    }

    .pill-glass {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 18px;
      border-radius: 999px;
      background: rgba(22, 24, 32, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.16);
      color: #D5D9E4;
      font-size: 18px;
      font-weight: 600;
      letter-spacing: 0.4px;
    }

    .title-font {
      font-family: 'Jura', 'PingFang SC', sans-serif;
      letter-spacing: 0.5px;
    }

    .engraved {
      font-family: 'BarlowSC', sans-serif;
      letter-spacing: 0.9px;
    }

    /* Typography Hierarchy */
    .hero-head {
      display: flex;
      flex-direction: column;
      gap: 14px;
      margin-top: 22px;
    }

    .hero-head.centered {
      align-items: center;
      text-align: center;
    }

    .eyebrow {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      width: fit-content;
      padding: 7px 18px;
      border-radius: 999px;
      background: rgba(230, 190, 78, 0.11);
      border: 1px solid rgba(230, 190, 78, 0.36);
      color: #E6BE4E;
      font-size: 19px;
      font-weight: 600;
      letter-spacing: 0.8px;
    }

    .eyebrow .mini-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #E6BE4E;
    }

    h1.headline {
      font-family: 'Jura', 'PingFang SC', 'Hiragino Sans GB', sans-serif;
      font-size: 68px;
      font-weight: 700;
      line-height: 1.15;
      letter-spacing: -0.6px;
      color: #F5F6F8;
    }

    h1.headline.cover-xl {
      font-size: 74px;
      line-height: 1.14;
    }

    h1.headline .gold {
      background: linear-gradient(135deg, #F5D77F 0%, #E6BE4E 55%, #C99D2E 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .subtitle {
      font-size: 25px;
      line-height: 1.44;
      color: #9AA1B2;
      font-weight: 400;
    }

    .subtitle strong {
      color: #E5E8F0;
      font-weight: 600;
    }

    /* Stage & Phone Hardware Bezel */
    .stage {
      position: relative;
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 6px 0;
    }

    .phone-frame {
      position: relative;
      padding: 11px;
      border-radius: 44px;
      background: linear-gradient(155deg, rgba(255,255,255,0.22) 0%, rgba(120,128,150,0.16) 28%, rgba(28,32,42,0.95) 65%, rgba(255,255,255,0.12) 100%);
      box-shadow:
        0 34px 80px rgba(0, 0, 0, 0.78),
        0 0 0 1px rgba(255, 255, 255, 0.14),
        inset 0 1px 1px rgba(255, 255, 255, 0.25);
    }

    .phone-speaker {
      position: absolute;
      top: 4px;
      left: 50%;
      transform: translateX(-50%);
      width: 44px;
      height: 3px;
      border-radius: 99px;
      background: rgba(154, 161, 178, 0.35);
      z-index: 5;
    }

    .phone-screen {
      position: relative;
      width: 100%;
      aspect-ratio: 1080 / 2234;
      border-radius: 34px;
      overflow: hidden;
      background: #090A0F;
      box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.06);
    }

    .phone-screen img {
      position: absolute;
      left: 0;
      width: 100%;
      height: 108.5049%;
      top: -2.5962%;
      display: block;
      user-select: none;
    }

    .phone-gesture-bar {
      position: absolute;
      bottom: 7px;
      left: 50%;
      transform: translateX(-50%);
      width: 30%;
      height: 3.5px;
      border-radius: 99px;
      background: rgba(245, 246, 248, 0.26);
      z-index: 4;
    }

    .phone-glass-sheen {
      position: absolute;
      inset: 0;
      background: linear-gradient(125deg, rgba(255,255,255,0.065) 0%, transparent 28%, transparent 100%);
      pointer-events: none;
      z-index: 3;
    }

    .dual-spread {
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .phone-elev-up-back {
      position: relative;
      z-index: 1;
      filter: brightness(0.96);
    }

    .phone-elev-down-front {
      position: relative;
      z-index: 3;
      box-shadow:
        0 44px 100px rgba(0, 0, 0, 0.88),
        0 0 0 1px rgba(255, 255, 255, 0.18),
        inset 0 1px 1px rgba(255, 255, 255, 0.30);
    }

    /* Floating Callout Badges */
    .float-chip {
      position: absolute;
      z-index: 6;
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 12px 20px;
      border-radius: 18px;
      background: linear-gradient(180deg, rgba(28, 31, 42, 0.94), rgba(16, 18, 26, 0.92));
      border: 1px solid rgba(255, 255, 255, 0.18);
      box-shadow: 0 18px 40px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.24);
      backdrop-filter: blur(18px);
      white-space: nowrap;
    }

    .float-chip.gold-edge {
      border-color: rgba(230, 190, 78, 0.50);
      background: linear-gradient(180deg, rgba(35, 31, 22, 0.95), rgba(18, 17, 14, 0.94));
    }

    .float-chip .fc-k {
      font-size: 18px;
      color: #9AA1B2;
      font-weight: 500;
    }

    .float-chip .fc-v {
      font-size: 20px;
      color: #F5F6F8;
      font-weight: 700;
    }

    .float-chip.gold-edge .fc-v {
      color: #E6BE4E;
    }

    /* Smoked Liquid Glass Cards */
    .glass-card {
      background: linear-gradient(180deg, rgba(22, 24, 32, 0.88) 0%, rgba(16, 18, 24, 0.78) 100%);
      border: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow:
        0 20px 44px rgba(0, 0, 0, 0.45),
        inset 0 1px 0 rgba(255, 255, 255, 0.20);
      border-radius: 26px;
      padding: 24px 28px;
    }

    .glass-card.gold-rim {
      background: linear-gradient(180deg, rgba(36, 31, 20, 0.86) 0%, rgba(18, 17, 14, 0.88) 100%);
      border-color: rgba(230, 190, 78, 0.45);
      box-shadow:
        0 22px 50px rgba(0, 0, 0, 0.55),
        inset 0 1px 0 rgba(245, 215, 127, 0.30);
    }

    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }

    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }

    .card-kicker {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-family: 'BarlowSC', sans-serif;
      font-size: 16px;
      font-weight: 600;
      letter-spacing: 0.9px;
      color: #E6BE4E;
      margin-bottom: 8px;
    }

    .card-kicker.sky {
      color: #8FB4E6;
    }

    .card-kicker.green {
      color: #34C77B;
    }

    .card-title {
      font-family: 'Jura', 'PingFang SC', sans-serif;
      font-size: 25px;
      font-weight: 700;
      color: #F5F6F8;
      margin-bottom: 6px;
      line-height: 1.25;
    }

    .card-desc {
      font-size: 20px;
      line-height: 1.48;
      color: #9AA1B2;
    }

    .card-desc strong {
      color: #E8EBF2;
      font-weight: 600;
    }

    .chip-row {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }

    .spec-chip {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 8px 16px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.055);
      border: 1px solid rgba(255, 255, 255, 0.14);
      font-size: 19px;
      font-weight: 600;
      color: #ECEEF4;
    }

    .spec-chip.active {
      background: #F4F5F7;
      border-color: #F4F5F7;
      color: #0B0C10;
    }

    .spec-chip.gold {
      background: rgba(230, 190, 78, 0.14);
      border-color: rgba(230, 190, 78, 0.48);
      color: #E6BE4E;
    }

    .cover-pill {
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 20px 24px;
      border-radius: 22px;
      background: linear-gradient(180deg, rgba(22, 24, 32, 0.88), rgba(16, 18, 24, 0.78));
      border: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18);
    }

    .cover-pill-icon {
      width: 44px;
      height: 44px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(230, 190, 78, 0.12);
      border: 1px solid rgba(230, 190, 78, 0.34);
      color: #E6BE4E;
      font-size: 20px;
      font-weight: 700;
      flex-shrink: 0;
    }

    .cover-pill-title {
      font-family: 'Jura', 'PingFang SC', sans-serif;
      font-size: 23px;
      font-weight: 700;
      color: #F5F6F8;
      line-height: 1.25;
    }

    .cover-pill-sub {
      font-size: 18px;
      color: #9AA1B2;
      margin-top: 2px;
    }

    /* Footer Progress Chrome */
    .footerbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-top: 18px;
      margin-top: 18px;
      border-top: 1px solid rgba(255, 255, 255, 0.085);
    }

    .footer-meta {
      font-family: 'BarlowSC', sans-serif;
      font-size: 16px;
      font-weight: 600;
      letter-spacing: 1.1px;
      color: #636A7B;
    }

    .footer-progress {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .pager-dots {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .pager-dot {
      width: 7px;
      height: 7px;
      border-radius: 999px;
      background: rgba(154, 161, 178, 0.25);
    }

    .pager-dot.on {
      width: 24px;
      background: linear-gradient(90deg, #E6BE4E, #C99D2E);
    }

    .page-num {
      font-family: 'Jura', 'BarlowSC', sans-serif;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 1.2px;
      color: #9AA1B2;
    }
    """


def render_shell(
    page_idx: int,
    top_right_tag: str,
    head_html: str,
    stage_html: str,
    bottom_html: str,
    reticle_top_pct: int = 44,
    reticle_size: int = 920,
    reticle_opacity: float = 0.85,
) -> str:
    dots = "".join(
        f'<span class="pager-dot{" on" if i == page_idx else ""}"></span>'
        for i in range(1, 8)
    )
    reticle = build_reticle_svg(size=reticle_size, opacity=reticle_opacity, show_coating=True)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=1080, initial-scale=1.0"/>
  <style>
    {base_styles()}
  </style>
</head>
<body>
  <div class="poster">
    <div class="bg-reticle-wrap" style="padding-top: {(reticle_top_pct - 50) * 2}%">
      {reticle}
    </div>

    <header class="topbar">
      <div class="brand-lockup">
        <img class="brand-icon-thumb" src="/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png" alt="NiKonnect"/>
        <span class="brand-wordmark"><span class="ni">Ni</span>Konnect</span>
      </div>
      <div class="top-meta">
        <span class="pill-glass">{top_right_tag}</span>
        <span class="pill-gold title-font">{page_idx:02d} / 07</span>
      </div>
    </header>

    {head_html}

    <main class="stage">
      {stage_html}
    </main>

    <section class="bottom-area">
      {bottom_html}
    </section>

    <footer class="footerbar">
      <div class="footer-meta">NIKON Z SERIES · ANDROID 13+ · v2.0.0 · 100% LOCAL</div>
      <div class="footer-progress">
        <div class="pager-dots">{dots}</div>
        <span class="page-num">{page_idx:02d} / 07</span>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def poster_01_cover() -> str:
    head = """
    <section class="hero-head centered" style="margin-top: 16px;">
      <div class="eyebrow"><span class="mini-dot"></span><span>开源免费 · 全新 v2.0.0 · 专为尼康打造</span></div>
      <h1 class="headline cover-xl">告别笨重传图套件<br/><span class="gold">尼康极速无线工作流</span></h1>
      <p class="subtitle">直连相机热点 · AI Ultra HDR · 10-bit HIF · N-Log 调色直出</p>
    </section>
    """
    stage = phone_mockup(
        "docs/screenshots/connect-fx-z8.png",
        width_px=454,
        style_attr="transform: translateY(14px);",
    )
    bottom = """
    <div class="grid-2">
      <div class="cover-pill">
        <div class="cover-pill-icon engraved">AI</div>
        <div>
          <div class="cover-pill-title">AI Ultra HDR 升格</div>
          <div class="cover-pill-sub">普通 JPG 一键点亮高光层次</div>
        </div>
      </div>
      <div class="cover-pill">
        <div class="cover-pill-icon engraved">10b</div>
        <div>
          <div class="cover-pill-title">10-bit HIF 不发灰</div>
          <div class="cover-pill-sub">原生 HLG 映射与 4 格式导出</div>
        </div>
      </div>
      <div class="cover-pill">
        <div class="cover-pill-icon engraved">LUT</div>
        <div>
          <div class="cover-pill-title">10 款 3D LUT 直出</div>
          <div class="cover-pill-sub">N-Log 实时套色 · 保留原帧率</div>
        </div>
      </div>
      <div class="cover-pill">
        <div class="cover-pill-icon" style="color:#34C77B;border-color:rgba(52,199,123,0.35);background:rgba(52,199,123,0.12);">✓</div>
        <div>
          <div class="cover-pill-title">100% 本地零追踪</div>
          <div class="cover-pill-sub">无需登录 · 开源无广告</div>
        </div>
      </div>
    </div>
    """
    return render_shell(1, "OPEN SOURCE · v2.0.0", head, stage, bottom, reticle_top_pct=47, reticle_size=980, reticle_opacity=0.95)


def poster_02_connect_cards() -> str:
    head = """
    <section class="hero-head">
      <div class="eyebrow"><span class="mini-dot"></span><span>高速直连与存储卡管理</span></div>
      <h1 class="headline">秒连相机热点<br/><span class="gold">画幅与双卡槽一眼识别</span></h1>
      <p class="subtitle">不绑账号、不做繁琐配对，直连后即刻看清机身型号与双卡余量</p>
    </section>
    """
    left_back = phone_mockup(
        "docs/screenshots/connect-dx-z50ii.png",
        width_px=392,
        extra_class="phone-elev-up-back",
        style_attr="transform: translate(12px, -32px);",
    )
    right_front = phone_mockup(
        "docs/screenshots/gallery-cards.png",
        width_px=408,
        extra_class="phone-elev-down-front",
        style_attr="transform: translate(-12px, 28px);",
    )
    chip = """
    <div class="float-chip gold-edge" style="left: 56px; bottom: 26px;">
      <span class="fc-k engraved">SLOT 1 + 2</span>
      <span class="fc-v">CFexpress B · SDXC 独立直达</span>
    </div>
    """
    stage = f'<div class="dual-spread">{left_back}{right_front}{chip}</div>'
    bottom = """
    <div class="grid-2">
      <div class="glass-card">
        <div class="card-kicker">FX · DX AUTO DETECT</div>
        <div class="card-title">机身画幅自动判定</div>
        <div class="card-desc">完整覆盖 <strong>Z9 / Z8 / Z6III / Zf / Z50II / Z30</strong> 等 Z 系列与 Wi-Fi 单反，支持同局域网与手动 IP 直连。</div>
      </div>
      <div class="glass-card">
        <div class="card-kicker sky">DUAL CARD SLOTS</div>
        <div class="card-title">双存储卡清晰读卡</div>
        <div class="card-desc">直观展示 <strong>CFexpress Type B / XQD / SDXC</strong> 剩余容量刻度，双卡目录分槽进入不混杂。</div>
      </div>
    </div>
    """
    return render_shell(2, "直连 · 双卡槽", head, stage, bottom, reticle_top_pct=46, reticle_size=880, reticle_opacity=0.72)


def poster_03_gallery_filter() -> str:
    head = """
    <section class="hero-head">
      <div class="eyebrow"><span class="mini-dot"></span><span>双轨相册与精准筛选</span></div>
      <h1 class="headline">照片视频彻底分栏<br/><span class="gold">机内星标一键直出</span></h1>
      <p class="subtitle">从相册入口就把静态照片与视频工程拆开，挑片不再在混杂瀑布流里翻找</p>
    </section>
    """
    left_front = phone_mockup(
        "docs/screenshots/gallery-grid.png",
        width_px=408,
        extra_class="phone-elev-down-front",
        style_attr="transform: translate(12px, 28px);",
    )
    right_back = phone_mockup(
        "docs/screenshots/gallery-filter-sheet.png",
        width_px=392,
        extra_class="phone-elev-up-back",
        style_attr="transform: translate(-12px, -32px);",
    )
    chip = """
    <div class="float-chip gold-edge" style="right: 52px; bottom: 26px;">
      <span class="fc-k">快速挑片</span>
      <span class="fc-v">★ 仅看机内保护标记</span>
    </div>
    """
    stage = f'<div class="dual-spread">{left_front}{right_back}{chip}</div>'
    bottom = """
    <div class="grid-2">
      <div class="glass-card">
        <div class="card-kicker">SPLIT GALLERY</div>
        <div class="card-title">顶部双视图完全独立</div>
        <div class="card-desc"><strong>「照片」</strong>仅展示 JPG / HIF / NEF 与画幅选项；<strong>「视频」</strong>专注 MOV / MP4 / N-RAW 调色导出。</div>
      </div>
      <div class="glass-card">
        <div class="card-kicker sky">SMART FILTER</div>
        <div class="card-title">格式筛选 · 状态保持</div>
        <div class="card-desc">按拍摄时间从早到晚默认对齐，支持<strong>机内保护标记</strong>快速筛选；切页再返回仍自动记住当前条件。</div>
      </div>
    </div>
    """
    return render_shell(3, "分栏相册 · 筛选", head, stage, bottom, reticle_top_pct=46, reticle_size=880, reticle_opacity=0.72)


def poster_04_ai_ultrahdr() -> str:
    head = """
    <section class="hero-head centered">
      <div class="eyebrow"><span class="mini-dot"></span><span>端侧 AI ULTRA HDR · ICLR 2025</span></div>
      <h1 class="headline">普通 JPG 也能发光<br/><span class="gold">原生 Ultra HDR 升格</span></h1>
      <p class="subtitle">下载直出即自动写入标准 Gain Map，手机相册即刻激发通透高光</p>
    </section>
    """
    phone = phone_mockup("docs/screenshots/photo-download-sheet.png", width_px=448)
    gain_badge = """
    <div class="float-chip gold-edge" style="right: 18px; top: 88px; flex-direction: column; align-items: flex-start; gap: 8px; padding: 16px 22px;">
      <div style="display:flex;align-items:center;justify-content:space-between;width:100%;gap:14px;">
        <span class="engraved" style="font-size: 14px; color: #E6BE4E;">GAIN MAP BOOST</span>
        <svg width="46" height="18" viewBox="0 0 46 18" fill="none">
          <path d="M2 15 C 16 15, 22 14, 29 9 C 34 5, 39 2, 44 2" stroke="#E6BE4E" stroke-width="2.2" stroke-linecap="round"/>
          <path d="M2 15 L 44 15" stroke="rgba(154,161,178,0.35)" stroke-width="1" stroke-dasharray="3 3"/>
        </svg>
      </div>
      <span style="font-size: 28px; font-weight: 700; color: #F5F6F8;">5.0× <span style="font-size: 18px; color: #9AA1B2; font-weight: 500;">(+2.32 Stops)</span></span>
      <span style="font-size: 16px; color: #9AA1B2;">暗部不发灰 · 仅提亮高光</span>
    </div>
    """
    pair_badge = """
    <div class="float-chip" style="left: 16px; top: 276px; flex-direction: column; align-items: flex-start; gap: 5px; padding: 14px 20px;">
      <span class="engraved" style="font-size: 14px; color: #8FB4E6;">NEF+JPG PAIR</span>
      <span style="font-size: 21px; font-weight: 700; color: #F5F6F8;">原图 · 12 MP · 5 MP</span>
      <span style="font-size: 16px; color: #9AA1B2;">支持协同勾选 NEF 源文件</span>
    </div>
    """
    stage = f'<div style="position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;">{phone}{gain_badge}{pair_badge}</div>'
    bottom = """
    <div class="grid-3">
      <div class="glass-card" style="padding: 22px;">
        <div class="card-kicker">PAPER MODEL</div>
        <div class="card-title engraved" style="font-size: 27px; color: #E6BE4E;">ICLR 2025</div>
        <div class="card-desc" style="font-size: 18px;">基于开源 <strong>GMNet</strong> 双分支增益图网络，高光判断更懂摄影语义</div>
      </div>
      <div class="glass-card" style="padding: 22px;">
        <div class="card-kicker sky">ON-DEVICE FP16</div>
        <div class="card-title engraved" style="font-size: 27px;">3.41 MB</div>
        <div class="card-desc" style="font-size: 18px;">半精度轻量化打包 + 导向滤波防光晕，全程断网本机秒算</div>
      </div>
      <div class="glass-card" style="padding: 22px;">
        <div class="card-kicker green">DUAL ENGINE</div>
        <div class="card-title" style="font-size: 26px;">双引擎切换</div>
        <div class="card-desc" style="font-size: 18px;">默认 AI 智能模型，也可在设置切至极速算法或随时关闭</div>
      </div>
    </div>
    """
    return render_shell(4, "AI ULTRA HDR", head, stage, bottom, reticle_top_pct=45, reticle_size=900, reticle_opacity=0.80)


def poster_05_hif_hdr() -> str:
    head = """
    <section class="hero-head centered">
      <div class="eyebrow"><span class="mini-dot"></span><span>10-BIT HLG .HIF 原生 HDR 破局</span></div>
      <h1 class="headline">终结 HIF 传图发灰<br/><span class="gold">10-bit 真 HDR 亮起来</span></h1>
      <p class="subtitle">物理还原尼康 BT.2020 HLG 高光动态范围，大屏审片与导出一样通透</p>
    </section>
    """
    left_back = phone_mockup(
        "docs/screenshots/preview-loupe.png",
        width_px=388,
        extra_class="phone-elev-up-back",
        style_attr="transform: translate(12px, -30px);",
    )
    right_front = phone_mockup(
        "docs/screenshots/hif-download-sheet.png",
        width_px=404,
        extra_class="phone-elev-down-front",
        style_attr="transform: translate(-12px, 26px);",
    )
    callout = """
    <div class="float-chip gold-edge" style="left: 44px; bottom: 22px;">
      <span class="fc-k engraved">HLG → HDR</span>
      <span class="fc-v">保留 10-bit 真实高光余量</span>
    </div>
    """
    stage = f'<div class="dual-spread">{left_back}{right_front}{callout}</div>'
    bottom = """
    <div class="glass-card" style="display:flex;flex-direction:column;gap:16px;padding:22px 26px;">
      <div style="display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:16px;">
        <div style="padding:13px 16px;border-radius:16px;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);">
          <div style="font-size:15px;color:#9AA1B2;margin-bottom:3px;">传统传图软件痛点</div>
          <div style="font-size:20px;font-weight:700;color:#C5CAD6;">手机不识 HLG → <span style="color:#E55366;">发灰偏暗</span></div>
        </div>
        <div style="font-size:24px;color:#E6BE4E;font-weight:700;">→</div>
        <div style="padding:13px 16px;border-radius:16px;background:rgba(230,190,78,0.10);border:1px solid rgba(230,190,78,0.36);">
          <div style="font-size:15px;color:#E6BE4E;margin-bottom:3px;">NiKonnect 物理重映射</div>
          <div style="font-size:20px;font-weight:700;color:#F5F6F8;">安卓相册 <span style="color:#34C77B;">高亮真 HDR 激发</span></div>
        </div>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
        <span style="font-size:18px;color:#9AA1B2;white-space:nowrap;">4 种导出：</span>
        <div class="chip-row">
          <span class="spec-chip gold">Ultra HDR JPG · 推荐</span>
          <span class="spec-chip">标准 JPG</span>
          <span class="spec-chip">.heic</span>
          <span class="spec-chip">10-bit .HIF 原档</span>
        </div>
      </div>
    </div>
    """
    return render_shell(5, "10-BIT HIF", head, stage, bottom, reticle_top_pct=44, reticle_size=900, reticle_opacity=0.78)


def poster_06_video_lut() -> str:
    head = """
    <section class="hero-head">
      <div class="eyebrow"><span class="mini-dot"></span><span>N-LOG 灰片实时 3D LUT 调色</span></div>
      <h1 class="headline">灰片手机实时套色<br/><span class="gold">10 款 LUT 原帧率直出</span></h1>
      <p class="subtitle">外拍不必回电脑进剪辑软件，选片时即刻预览还原效果、长按对比原片</p>
    </section>
    """
    left_front = phone_mockup(
        "docs/screenshots/video-preview-original.png",
        width_px=406,
        extra_class="phone-elev-down-front",
        style_attr="transform: translate(12px, 28px);",
    )
    right_back = phone_mockup(
        "docs/screenshots/video-download-sheet.png",
        width_px=390,
        extra_class="phone-elev-up-back",
        style_attr="transform: translate(-12px, -30px);",
    )
    chip = """
    <div class="float-chip gold-edge" style="right: 48px; bottom: 24px;">
      <span class="fc-k">长按对比</span>
      <span class="fc-v">1080p MP4 · 原帧率零丢帧</span>
    </div>
    """
    stage = f'<div class="dual-spread">{left_front}{right_back}{chip}</div>'
    bottom = """
    <div class="glass-card" style="display:flex;flex-direction:column;gap:14px;padding:22px 26px;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
        <span style="font-size:18px;font-weight:600;color:#E6BE4E;white-space:nowrap;">尼康 / RED 官方</span>
        <div class="chip-row">
          <span class="spec-chip active">709</span>
          <span class="spec-chip">FilmBias</span>
          <span class="spec-chip">Offset</span>
          <span class="spec-chip">Bleach</span>
          <span class="spec-chip">Achromic</span>
        </div>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
        <span style="font-size:18px;font-weight:600;color:#8FB4E6;white-space:nowrap;">NiKonnect 自研</span>
        <div class="chip-row">
          <span class="spec-chip">Neutral</span>
          <span class="spec-chip">Admiralty</span>
          <span class="spec-chip">Causeway</span>
          <span class="spec-chip">Diamond</span>
          <span class="spec-chip gold">Monkok</span>
        </div>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;padding-top:10px;border-top:1px solid rgba(255,255,255,0.08);font-size:19px;color:#9AA1B2;">
        <span>支持导入第三方 <strong style="color:#F5F6F8;">33× / 65× .cube</strong></span>
        <span>原帧率直出 <strong style="color:#E6BE4E;">24 / 30 / 60 / 120 fps</strong></span>
      </div>
    </div>
    """
    return render_shell(6, "3D LUT 视频调色", head, stage, bottom, reticle_top_pct=44, reticle_size=880, reticle_opacity=0.72)


def poster_07_transfer_opensource() -> str:
    head = """
    <section class="hero-head centered">
      <div class="eyebrow"><span class="mini-dot"></span><span>高稳传输 · 开源自由</span></div>
      <h1 class="headline">稳如有线 · 开源免费<br/><span class="gold">把传图主动权还给摄影师</span></h1>
      <p class="subtitle">整批总进度 + 机械刻度保活 + 按机型年月归档，点击记录直达系统相册</p>
    </section>
    """
    left = phone_mockup(
        "docs/screenshots/transfer-queue.png",
        width_px=394,
        style_attr="transform: translateY(-10px);",
    )
    right = phone_mockup(
        "docs/screenshots/settings-dial.png",
        width_px=394,
        style_attr="transform: translateY(14px);",
    )
    stage = f'<div style="display:flex;align-items:center;justify-content:center;gap:30px;width:100%;">{left}{right}</div>'
    bottom = """
    <div class="glass-card gold-rim" style="display:flex;flex-direction:column;gap:16px;padding:24px 30px;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:16px;">
        <div style="display:flex;align-items:center;gap:16px;">
          <img src="/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png" alt="NiKonnect" style="width:62px;height:62px;border-radius:16px;border:1px solid rgba(255,255,255,0.2);box-shadow:0 8px 20px rgba(0,0,0,0.6);"/>
          <div>
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
              <span class="title-font" style="font-size:25px;font-weight:700;color:#F5F6F8;"><span style="color:#E6BE4E;">Ni</span>Konnect · GitHub 开源</span>
              <span class="pill-gold title-font" style="padding:4px 12px;font-size:15px;">v2.0.0</span>
            </div>
            <div style="font-size:26px;font-weight:700;color:#E6BE4E;letter-spacing:-0.1px;">github.com/ARCHIC001/NikonSnap</div>
          </div>
        </div>
        <div style="text-align:right;">
          <div style="font-size:17px;color:#9AA1B2;">系统要求</div>
          <div class="title-font" style="font-size:24px;font-weight:700;color:#F5F6F8;margin-top:2px;">Android 13+</div>
        </div>
      </div>
      <div class="chip-row" style="justify-content:space-between;">
        <span class="spec-chip gold">机械刻度保活 10s–90s</span>
        <span class="spec-chip">断线自动续传</span>
        <span class="spec-chip">按机型年月归档</span>
        <span class="spec-chip" style="border-color:rgba(52,199,123,0.4);color:#34C77B;background:rgba(52,199,123,0.10);">零追踪 · 无广告</span>
      </div>
    </div>
    """
    return render_shell(7, "传输 · 开源获取", head, stage, bottom, reticle_top_pct=43, reticle_size=880, reticle_opacity=0.72)


POSTERS = [
    ("poster_01_cover.png", poster_01_cover),
    ("poster_02_connect_cards.png", poster_02_connect_cards),
    ("poster_03_gallery_filter.png", poster_03_gallery_filter),
    ("poster_04_ai_ultrahdr.png", poster_04_ai_ultrahdr),
    ("poster_05_hif_hdr.png", poster_05_hif_hdr),
    ("poster_06_video_lut.png", poster_06_video_lut),
    ("poster_07_transfer_opensource.png", poster_07_transfer_opensource),
]


def main() -> int:
    if not os.path.exists(EDGE_BIN):
        print(f"ERROR: Microsoft Edge not found at {EDGE_BIN}", file=sys.stderr)
        return 1

    HTML_DIR.mkdir(parents=True, exist_ok=True)
    for idx, (filename, builder) in enumerate(POSTERS, start=1):
        html_path = HTML_DIR / f"poster_{idx:02d}.html"
        html_path.write_text(builder(), encoding="utf-8")

    handler = functools.partial(QuietHandler, directory=str(ROOT_DIR))
    with ThreadedTCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        profile_dir = HTML_DIR / ".edge_profile"
        if profile_dir.exists():
            shutil.rmtree(profile_dir)

        try:
            for idx, (filename, _) in enumerate(POSTERS, start=1):
                out_png = POSTERS_DIR / filename
                url = f"http://127.0.0.1:{port}/docs/posters/html/poster_{idx:02d}.html"
                cmd = [
                    EDGE_BIN,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--no-sandbox",
                    "--no-first-run",
                    "--disable-default-apps",
                    f"--user-data-dir={profile_dir}",
                    "--force-device-scale-factor=1",
                    "--window-size=1080,1920",
                    "--virtual-time-budget=3000",
                    f"--screenshot={out_png}",
                    url,
                ]
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
                if res.returncode != 0 or not out_png.exists():
                    print(f"FAILED {filename}: rc={res.returncode}\n{res.stderr}", file=sys.stderr)
                    return 1
                w, h = verify_png_dimensions(out_png)
                size_kb = out_png.stat().st_size / 1024
                print(f"OK {filename}: {w}x{h} ({size_kb:.1f} KiB)")
        finally:
            httpd.shutdown()
            if profile_dir.exists():
                shutil.rmtree(profile_dir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
