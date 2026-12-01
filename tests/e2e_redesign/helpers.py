"""Opaque-box Playwright helpers, WCAG AA contrast evaluator, and test registry for SvaraBridge E2E Redesign."""
from __future__ import annotations

import colorsys
import io
import math
import os
import struct
import time
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Browser, BrowserContext, Locator, Page, expect

ROUTES: tuple[str, ...] = (
    "/patient",
    "/phrases",
    "/decks",
    "/voice",
    "/sos",
    "/profile",
    "/desk",
    "/lab",
)

SECONDARY_ROUTES: tuple[str, ...] = ("/profile", "/desk", "/lab")

DEFAULT_ORIGIN = os.environ.get("SVARA_TEST_ORIGIN", "http://127.0.0.1:8080")


@dataclass
class TestContext:
    origin: str
    repo_root: Path
    shots_dir: Path
    browser: Browser


@dataclass
class TestCase:
    tier: int
    feature: str
    name: str
    fn: Callable[[TestContext], None]


REGISTRY: list[TestCase] = []


def register_test(tier: int, feature: str, name: str) -> Callable[[Callable[[TestContext], None]], Callable[[TestContext], None]]:
    """Register an opaque-box test case without using unittest test_* naming."""

    def decorator(fn: Callable[[TestContext], None]) -> Callable[[TestContext], None]:
        REGISTRY.append(TestCase(tier=tier, feature=feature, name=name, fn=fn))
        return fn

    return decorator


def launch_chromium(playwright: Any) -> Browser:
    """Launch Chromium with fake media stream flags matching existing repository suites."""
    return playwright.chromium.launch(
        executable_path=os.environ.get("CHROMIUM_PATH"),
        args=[
            "--use-fake-ui-for-media-stream",
            "--use-fake-device-for-media-stream",
        ],
    )


def new_context(
    browser: Browser,
    *,
    width: int = 1280,
    height: int = 800,
    mic: bool = True,
    reduced_motion: str = "no-preference",
    color_scheme: str = "light",
) -> BrowserContext:
    kwargs: dict[str, Any] = {
        "viewport": {"width": width, "height": height},
        "reduced_motion": reduced_motion,
        "color_scheme": color_scheme,
    }
    if mic:
        kwargs["permissions"] = ["microphone"]
    return browser.new_context(**kwargs)


def attach_error_listeners(page: Page) -> tuple[list[str], list[str], list[tuple[int, str]]]:
    """Attach pageerror, console.error, and HTTP >= 500 listeners."""
    page_errors: list[str] = []
    console_errors: list[str] = []
    bad_responses: list[tuple[int, str]] = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "console",
        lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
    )
    page.on(
        "response",
        lambda res: bad_responses.append((res.status, res.url)) if res.status >= 500 else None,
    )
    return page_errors, console_errors, bad_responses


def assert_clean_errors(
    page_errors: list[str],
    console_errors: list[str],
    bad_responses: list[tuple[int, str]],
    context_label: str = "",
) -> None:
    prefix = f"[{context_label}] " if context_label else ""
    assert not page_errors, f"{prefix}Page errors: {page_errors}"
    assert not console_errors, f"{prefix}Console errors: {console_errors}"
    assert not bad_responses, f"{prefix}HTTP >=500 responses: {bad_responses}"


def goto_settled(page: Page, url: str, *, is_ws_room: bool = False) -> None:
    """Navigate cleanly and wait for networkidle (or domcontentloaded for WS rooms) + fonts."""
    wait_mode = "domcontentloaded" if is_ws_room else "networkidle"
    resp = page.goto(url, wait_until=wait_mode, timeout=30000)
    if url.startswith("http"):
        assert resp is not None and resp.status < 400, f"Unexpected HTTP status for {url}: {resp.status if resp else None}"
    page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
    page.wait_for_timeout(120)


def style_guide_path(repo_root: Path) -> Path:
    path = repo_root / "web" / "style-guide.html"
    assert path.is_file(), f"Standalone style guide missing: {path} (R1 deliverable)"
    return path


def style_guide_uri(repo_root: Path) -> str:
    return style_guide_path(repo_root).resolve().as_uri()


def make_short_wav(duration_ms: int = 120, sample_rate: int = 16000) -> bytes:
    """Generate a valid tiny 16kHz 16-bit mono PCM WAV in memory for deterministic TTS stubbing."""
    num_frames = max(160, int(sample_rate * duration_ms / 1000))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * num_frames)
    return buf.getvalue()


def stub_speech_route(page: Page, duration_ms: int = 120) -> None:
    """Stub /api/speech?* with a valid tiny PCM WAV so audio playback completes deterministically."""
    wav_bytes = make_short_wav(duration_ms=duration_ms)

    def _fulfill(route: Any) -> None:
        route.fulfill(
            status=200,
            headers={
                "Content-Type": "audio/wav",
                "X-TTS-Ms": "12",
                "X-TTS-Engine": "stub-pcm",
            },
            body=wav_bytes,
        )

    page.route("**/api/speech?*", _fulfill)
    page.route("**/api/speech", _fulfill)


def stub_assist_route(
    page: Page,
    repaired_text: str = "सोमवार शाम 4 बजे मिल सकते हैं।",
    replies: list[dict[str, str]] | None = None,
) -> None:
    """Stub /api/assist?* deterministically for clarity-assist & quick-reply tests."""
    default_replies = replies or [
        {"label": "Accept slot", "text": "सोमवार शाम 4 बजे ठीक है।", "intent_hint": "Accept"},
        {"label": "Ask to repeat", "text": "कृपया समय दोहराएं।", "intent_hint": "Clarify"},
    ]

    def _fulfill(route: Any) -> None:
        mode = "repair"
        try:
            body = route.request.post_data_json
            if isinstance(body, dict) and isinstance(body.get("mode"), str):
                mode = body["mode"]
        except Exception:
            query = parse_qs(urlsplit(route.request.url).query)
            mode = query.get("mode", ["repair"])[0]
        if mode == "replies":
            route.fulfill(json={"replies": default_replies, "engine": "stub", "latency_ms": 12})
        else:
            route.fulfill(
                json={
                    "repaired": repaired_text,
                    "note": "Deterministic stub repair",
                    "engine": "stub",
                    "latency_ms": 12,
                }
            )

    page.route("**/api/assist*", _fulfill)


def stub_transcribe_route(page: Page, script: list[dict[str, Any] | None]) -> None:
    """Stub /api/turns/transcribe?* using an ordered list of ASR payloads."""
    items = iter(script)

    def _fulfill(route: Any) -> None:
        query = parse_qs(urlsplit(route.request.url).query)
        turn_id = query.get("turn_id", ["turn-1"])[0]
        revision = int(query.get("revision", ["1"])[0])
        try:
            item = next(items)
        except StopIteration:
            item = {"raw_text": "हाँ ठीक है", "audio_ms": 1200, "processing_ms": 150, "queue_ms": 0}
        if item is None:
            route.fulfill(
                json={
                    "turn_id": "previous-turn-mismatch",
                    "revision": revision,
                    "raw_text": "ignored stale turn",
                    "audio_ms": 1200,
                }
            )
            return
        route.fulfill(
            json={
                "turn_id": item.get("turn_id", turn_id),
                "revision": item.get("revision", revision),
                "raw_text": item["raw_text"],
                "audio_ms": item.get("audio_ms", 1200),
                "processing_ms": item.get("processing_ms", 180),
                "queue_ms": item.get("queue_ms", 0),
            }
        )

    page.route("**/api/turns/transcribe?*", _fulfill)


def rgb_to_hsl_deg(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Convert 0..255 RGB to (Hue 0..360, Sat 0..1, Light 0..1)."""
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return h * 360.0, s, l


def hue_distance_deg(h1: float, h2: float) -> float:
    diff = abs(h1 - h2) % 360.0
    return min(diff, 360.0 - diff)


def is_emerald_hue(rgb: tuple[float, float, float]) -> bool:
    r, g, b = rgb
    h, s, _ = rgb_to_hsl_deg(r, g, b)
    return (145.0 <= h <= 198.0) and s >= 0.15 and (g >= r or b >= r)


def is_crimson_hue(rgb: tuple[float, float, float]) -> bool:
    r, g, b = rgb
    h, s, _ = rgb_to_hsl_deg(r, g, b)
    return (h <= 22.0 or h >= 338.0) and s >= 0.25 and r >= 140 and r > g * 1.5 and r > b * 1.5


def rel_luminance(rgb: tuple[float, float, float]) -> float:
    def _lin(c: float) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
    l1 = rel_luminance(c1)
    l2 = rel_luminance(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


_WCAG_JS = r"""
(selectors) => {
  const parseColor = (str) => {
    if (!str || str === 'transparent') return [0, 0, 0, 0];
    let m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+%?))?\s*\)/i);
    if (m) {
      let a = 1;
      if (m[4] !== undefined) {
        a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
      }
      return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), a];
    }
    m = str.match(/color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+%?))?\s*\)/i);
    if (m) {
      let a = 1;
      if (m[4] !== undefined) {
        a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
      }
      return [parseFloat(m[1]) * 255, parseFloat(m[2]) * 255, parseFloat(m[3]) * 255, a];
    }
    return null;
  };

  const blend = (fg, bg) => {
    const a = fg[3];
    if (a >= 0.999) return [fg[0], fg[1], fg[2], 1];
    if (a <= 0.001) return [bg[0], bg[1], bg[2], bg[3] ?? 1];
    const outA = a + (bg[3] ?? 1) * (1 - a);
    if (outA <= 0.001) return [0, 0, 0, 0];
    return [
      (fg[0] * a + bg[0] * (bg[3] ?? 1) * (1 - a)) / outA,
      (fg[1] * a + bg[1] * (bg[3] ?? 1) * (1 - a)) / outA,
      (fg[2] * a + bg[2] * (bg[3] ?? 1) * (1 - a)) / outA,
      outA,
    ];
  };

  const relLum = (c) => {
    const lin = (v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  };

  const ratio = (c1, c2) => {
    const l1 = relLum(c1);
    const l2 = relLum(c2);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };

  const isHairlineBgSize = (bgSize) => {
    if (!bgSize || bgSize === 'auto') return false;
    const parts = bgSize.split(',').map(s => s.trim()).filter(Boolean);
    if (parts.length === 0) return false;
    return parts.every(part => {
      const dims = part.split(/\s+/);
      return dims.some(d => {
        if (!d.endsWith('px')) return false;
        const val = parseFloat(d);
        return !Number.isNaN(val) && val <= 2.1;
      });
    });
  };

  const extractGradientStops = (bgImage, bgSize) => {
    if (!bgImage || bgImage === 'none') return [];
    if (!bgImage.includes('gradient(')) return [];
    if (isHairlineBgSize(bgSize)) return [];
    const matches = bgImage.match(/rgba?\([^)]+\)|color\(srgb[^)]+\)/gi) || [];
    const stops = [];
    for (const tok of matches) {
      const c = parseColor(tok);
      if (c && c[3] > 0.01) stops.push(c);
    }
    return stops;
  };

  const dedupColors = (list) => {
    const out = [];
    const seen = new Set();
    for (const c of list) {
      const key = `${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])}`;
      if (!seen.has(key)) {
        seen.add(key);
        out.push([c[0], c[1], c[2], 1]);
      }
      if (out.length >= 8) break;
    }
    return out;
  };

  const getAncestors = (el) => {
    const chain = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      chain.unshift(cur);
      cur = cur.parentElement;
    }
    return chain;
  };

  const resolveBackdropChain = (nodes) => {
    const htmlCs = getComputedStyle(document.documentElement);
    const rootBg = parseColor(htmlCs.backgroundColor);
    const isDarkScheme = (htmlCs.colorScheme || '').includes('dark') &&
      document.documentElement.getAttribute('data-theme') === 'dark';
    let candidates = (rootBg && rootBg[3] >= 0.999)
      ? [[rootBg[0], rootBg[1], rootBg[2], 1]]
      : [isDarkScheme ? [11, 20, 20, 1] : [255, 255, 255, 1]];

    for (const node of nodes) {
      const cs = getComputedStyle(node);
      const op = parseFloat(cs.opacity || '1');
      const bgCol = parseColor(cs.backgroundColor) || [0, 0, 0, 0];
      const stops = extractGradientStops(cs.backgroundImage, cs.backgroundSize);
      const next = [];
      for (const prior of candidates) {
        let localLayers = [blend(bgCol, prior)];
        if (stops.length > 0) {
          localLayers = [];
          for (const st of stops) {
            const overBg = blend(st, blend(bgCol, prior));
            localLayers.push(overBg);
          }
        }
        for (const layer of localLayers) {
          if (op < 0.999) {
            next.push(blend([layer[0], layer[1], layer[2], op], prior));
          } else {
            next.push(layer);
          }
        }
      }
      candidates = dedupColors(next);
    }
    return candidates;
  };

  const resolveTargetPairs = (el) => {
    const chain = getAncestors(el);
    const parentChain = chain.slice(0, -1);
    const parentBackdrops = resolveBackdropChain(parentChain);
    const cs = getComputedStyle(el);
    const op = parseFloat(cs.opacity || '1');
    const bgCol = parseColor(cs.backgroundColor) || [0, 0, 0, 0];
    const stops = extractGradientStops(cs.backgroundImage, cs.backgroundSize);
    const fgRaw = parseColor(cs.color) || [0, 0, 0, 1];
    const pairs = [];
    for (const pBg of parentBackdrops) {
      const baseLocal = blend(bgCol, pBg);
      const layers = stops.length > 0 ? stops.map(st => blend(st, baseLocal)) : [baseLocal];
      for (const localBg of layers) {
        const effBg = op < 0.999 ? blend([localBg[0], localBg[1], localBg[2], op], pBg) : localBg;
        const localFg = blend(fgRaw, localBg);
        const effFg = op < 0.999 ? blend([localFg[0], localFg[1], localFg[2], op], pBg) : localFg;
        pairs.push({ effFg, effBg, pBg });
      }
    }
    return pairs;
  };

  const hasDirectText = (el) => {
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.textContent && n.textContent.trim().length > 0) return true;
    }
    return false;
  };

  const isVisible = (el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    if (parseFloat(cs.opacity || '1') === 0) return false;
    const rect = el.getBoundingClientRect();
    if (rect.width < 1 || rect.height < 1) return false;
    if (el.closest('[aria-hidden="true"]')) return false;
    return true;
  };

  const selList = selectors && selectors.length ? selectors : [
    'button', 'a.button', 'a', 'h1', 'h2', 'h3', 'p', 'label',
    '[class*="badge"]', '[class*="pill"]', '[class*="kicker"]',
    '.svara-brand-sub', '.svara-kicker-label', '.svara-segmented-tab',
    '[role="status"]', '[role="alert"]', 'dt', 'dd', 'li'
  ];

  const seen = new Set();
  const violations = [];
  let checked = 0;

  for (const el of document.querySelectorAll(selList.join(','))) {
    if (seen.has(el)) continue;
    seen.add(el);
    if (!isVisible(el)) continue;
    const text = (el.innerText || el.textContent || '').trim();
    if (!text) continue;
    const isInteractive = el.matches('button, a.button, nav a, [role="tab"], [class*="badge"], [class*="pill"], [class*="kicker"], .svara-brand-sub, .svara-kicker-label, .svara-segmented-tab, [role="alert"], [role="status"]');
    if (!isInteractive && !hasDirectText(el)) continue;

    const cs = getComputedStyle(el);
    const fontSize = parseFloat(cs.fontSize || '16');
    const fontWeight = parseInt(cs.fontWeight || '400', 10) || 400;
    const isLarge = fontSize >= 24.0 || (fontSize >= 18.66 && fontWeight >= 700);
    const required = isLarge ? 3.0 : 4.5;

    const pairs = resolveTargetPairs(el);
    let minRatio = 99;
    let worstPair = null;
    for (const p of pairs) {
      const r = ratio(p.effFg, p.effBg);
      if (r < minRatio) {
        minRatio = r;
        worstPair = p;
      }
    }
    checked += 1;
    if (minRatio < required - 0.02) {
      violations.push({
        tag: el.tagName.toLowerCase(),
        cls: (el.className || '').toString().slice(0, 60),
        text: text.replace(/\s+/g, ' ').slice(0, 50),
        ratio: Number(minRatio.toFixed(2)),
        required,
        fontSize: Number(fontSize.toFixed(1)),
        fontWeight,
        fg: worstPair ? worstPair.effFg.slice(0, 3).map(Math.round) : null,
        bg: worstPair ? worstPair.effBg.slice(0, 3).map(Math.round) : null,
      });
    }
  }
  return { checked, violations };
}
"""


def audit_wcag_contrast(page: Page, selectors: list[str] | None = None) -> dict[str, Any]:
    """Run opaque-box WCAG AA contrast audit with gradient & opacity compositing."""
    return page.evaluate(_WCAG_JS, selectors or [])


def effective_page_luminance(page: Page) -> float:
    """Compute effective relative luminance of the main page surface."""
    rgb = page.evaluate(
        """() => {
          const parseColor = (str) => {
            if (!str || str === 'transparent') return [0, 0, 0, 0];
            let m = str.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+%?))?\\s*\\)/i);
            if (m) return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] ? parseFloat(m[4]) : 1];
            return [255, 255, 255, 1];
          };
          const hBg = parseColor(getComputedStyle(document.documentElement).backgroundColor);
          const bCs = getComputedStyle(document.body);
          const bBg = parseColor(bCs.backgroundColor);
          if (bBg[3] >= 0.9) return bBg.slice(0, 3);
          if (bCs.backgroundImage && bCs.backgroundImage.includes('gradient')) {
            const m = bCs.backgroundImage.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)/i);
            if (m) return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3])];
          }
          if (hBg[3] >= 0.9) return hBg.slice(0, 3);
          return [255, 255, 255];
        }"""
    )
    return rel_luminance((rgb[0], rgb[1], rgb[2]))


def activate_dark_mode(page: Page) -> str:
    """Activate dark mode using the 3-step opaque-box protocol: toggle -> media -> [data-theme='dark']."""
    # 1. Try visible UI toggle
    toggles = page.locator("button, [role='switch'], input[type='checkbox'], label")
    count = toggles.count()
    for i in range(min(count, 40)):
        el = toggles.nth(i)
        try:
            if not el.is_visible():
                continue
            label = (el.inner_text() or el.get_attribute("aria-label") or "").strip().lower()
            if any(k in label for k in ("dark", "night", "theme", "mode")):
                el.click()
                page.wait_for_timeout(120)
                if effective_page_luminance(page) < 0.18:
                    return "toggle"
        except Exception:
            continue

    # 2. Media emulation
    page.emulate_media(color_scheme="dark")
    page.wait_for_timeout(120)
    if effective_page_luminance(page) < 0.18:
        return "prefers-color-scheme"

    # 3. [data-theme="dark"] token activation
    page.evaluate("() => document.documentElement.setAttribute('data-theme', 'dark')")
    page.wait_for_timeout(80)
    if effective_page_luminance(page) < 0.18:
        return "data-theme"

    lum = effective_page_luminance(page)
    raise AssertionError(f"Dark mode failed to darken page surface below 0.18 luminance (got {lum:.3f})")


def element_bg_rgb(locator: Locator) -> tuple[float, float, float]:
    """Resolve effective RGB background color of an element (handling gradient first stop fallback)."""
    rgb = locator.evaluate(
        """(el) => {
          const parseColor = (str) => {
            if (!str || str === 'transparent') return [0, 0, 0, 0];
            const m = str.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\s*\\)/i);
            if (m) return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] ? parseFloat(m[4]) : 1];
            return null;
          };
          let cur = el;
          while (cur) {
            const cs = getComputedStyle(cur);
            const c = parseColor(cs.backgroundColor);
            if (c && c[3] >= 0.9) return c.slice(0, 3);
            if (cs.backgroundImage && cs.backgroundImage.includes('gradient')) {
              const m = cs.backgroundImage.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)/i);
              if (m) return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3])];
            }
            cur = cur.parentElement;
          }
          return [255, 255, 255];
        }"""
    )
    return (float(rgb[0]), float(rgb[1]), float(rgb[2]))


def audit_no_ai_slop(page: Page) -> list[str]:
    """Return list of detected AI-slop clichés on the current page."""
    issues: list[str] = page.evaluate(
        """() => {
          const hits = [];
          const beforeCs = getComputedStyle(document.body, '::before');
          if (beforeCs.content !== 'none' && beforeCs.backgroundImage !== 'none' &&
              (beforeCs.backgroundImage.includes('linear-gradient') || beforeCs.backgroundImage.includes('radial-gradient'))) {
            hits.push('body::before decorative grid/gradient aura present');
          }
          const bodyBg = getComputedStyle(document.body).backgroundImage;
          if (bodyBg && bodyBg.includes('linear-gradient') && getComputedStyle(document.body).backgroundSize.includes('px')) {
            hits.push('body decorative grid background present');
          }
          const bannedSelectors = [
            '.svara-hero-orb-a', '.svara-hero-orb-b', '.svara-dot-matrix',
            '.circular-text-container', '.svara-shine-border-ring', '.svara-shine-border',
            '.spotlight-card', '.spotlight-overlay', '.magnet-wrapper', '.decrypted-text',
            '#svara-goo-capsule', '#svara-orb-caustic', '#svara-prism-stroke'
          ];
          for (const sel of bannedSelectors) {
            const n = document.querySelectorAll(sel).length;
            if (n > 0) hits.push(`${sel} (${n})`);
          }
          for (const el of document.querySelectorAll('*')) {
            const cs = getComputedStyle(el);
            if (['dotMatrixPulse', 'circularSpin', 'shineSweep'].includes(cs.animationName)) {
              hits.push(`animation ${cs.animationName} on ${el.tagName}.${el.className}`);
            }
            if (el.getAttribute('aria-hidden') === 'true' && cs.position === 'absolute' && cs.borderRadius === '50%') {
              const r = el.getBoundingClientRect();
              if (r.width >= 120 && r.height >= 120 && cs.backgroundImage.includes('radial-gradient')) {
                hits.push(`oversized hidden orb ${Math.round(r.width)}x${Math.round(r.height)}`);
              }
            }
          }
          for (const c of document.querySelectorAll('canvas')) {
            const cs = getComputedStyle(c);
            const r = c.getBoundingClientRect();
            const z = parseInt(cs.zIndex || '0', 10) || 0;
            if (cs.position === 'fixed' || (r.width >= window.innerWidth * 0.9 && r.height >= window.innerHeight * 0.9) || z >= 1000) {
              hits.push(`fullscreen/fixed canvas overlay (${Math.round(r.width)}x${Math.round(r.height)}, z=${cs.zIndex})`);
            }
          }
          return hits;
        }"""
    )
    # Trigger a benign click to ensure ClickSpark doesn't spawn a fixed canvas dynamically
    page.mouse.click(40, 40)
    page.wait_for_timeout(80)
    post_click = page.evaluate(
        """() => {
          const hits = [];
          for (const c of document.querySelectorAll('canvas')) {
            const cs = getComputedStyle(c);
            const r = c.getBoundingClientRect();
            if (cs.position === 'fixed' || (r.width >= window.innerWidth * 0.9 && r.height >= window.innerHeight * 0.9)) {
              hits.push('post-click fullscreen/fixed canvas overlay');
            }
          }
          return hits;
        }"""
    )
    issues.extend(post_click)
    return issues


def audit_pointer_sweep_no_3d(page: Page) -> list[str]:
    """Sweep mouse over visible cards/primary buttons and assert no 3D perspective/tilt transforms appear."""
    targets = page.evaluate(
        """() => {
          const out = [];
          const els = document.querySelectorAll('main section, main article, button.primary');
          for (const el of els) {
            const r = el.getBoundingClientRect();
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden' || r.width < 40 || r.height < 30) continue;
            if (r.top >= window.innerHeight || r.bottom <= 0) continue;
            out.push({ x: r.left + Math.min(20, r.width / 3), y: r.top + Math.min(20, r.height / 3) });
            if (out.length >= 4) break;
          }
          return out;
        }"""
    )
    for pt in targets:
        page.mouse.move(pt["x"], pt["y"])
        page.wait_for_timeout(60)
        page.mouse.move(pt["x"] + 12, pt["y"] + 12)
        page.wait_for_timeout(60)

    return page.evaluate(
        """() => {
          const hits = [];
          for (const el of document.querySelectorAll('main section, main article, main div, button.primary')) {
            const inlineT = el.style.transform || '';
            const compT = getComputedStyle(el).transform || 'none';
            if (/perspective|rotateX|rotateY|scale3d/i.test(inlineT) || compT.startsWith('matrix3d(')) {
              hits.push(`3D transform on ${el.tagName}.${(el.className || '').toString().slice(0, 40)}: ${inlineT || compT}`);
            }
          }
          return hits;
        }"""
    )


def audit_no_nested_shadows(page: Page) -> list[str]:
    """Verify no shadowed card inside main contains another shadowed card/well."""
    return page.evaluate(
        """() => {
          const hits = [];
          const cards = document.querySelectorAll('main section, main article, main [class*="card"], main [class*="well"]');
          for (const outer of cards) {
            if (outer.closest('[role="dialog"]')) continue;
            const oCs = getComputedStyle(outer);
            if (oCs.display === 'none' || oCs.boxShadow === 'none') continue;
            for (const inner of outer.querySelectorAll('section, article, [class*="card"], [class*="well"]')) {
              const iCs = getComputedStyle(inner);
              if (iCs.display !== 'none' && iCs.boxShadow !== 'none') {
                hits.push(`nested box-shadow: ${outer.tagName}.${outer.className} -> ${inner.tagName}.${inner.className}`);
              }
            }
          }
          return hits;
        }"""
    )


def assert_zero_horizontal_overflow(page: Page, context_label: str = "") -> None:
    res = page.evaluate(
        """() => {
          const docOv = document.documentElement.scrollWidth > window.innerWidth;
          const bodyOv = document.body.scrollWidth > window.innerWidth;
          const clipped = [];
          for (const el of document.querySelectorAll('main *')) {
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') continue;
            const r = el.getBoundingClientRect();
            if (r.width < 2 || r.height < 2) continue;
            if (r.right > window.innerWidth + 2 || r.left < -2) {
              clipped.push(`${el.tagName}.${(el.className || '').toString().slice(0, 30)} [${Math.round(r.left)}..${Math.round(r.right)}]`);
              if (clipped.length >= 5) break;
            }
          }
          return {
            docScroll: document.documentElement.scrollWidth,
            bodyScroll: document.body.scrollWidth,
            innerWidth: window.innerWidth,
            docOv,
            bodyOv,
            clipped,
          };
        }"""
    )
    prefix = f"[{context_label}] " if context_label else ""
    assert not res["docOv"] and not res["bodyOv"], (
        f"{prefix}Horizontal overflow: doc={res['docScroll']} body={res['bodyScroll']} innerWidth={res['innerWidth']}"
    )
    assert not res["clipped"], f"{prefix}Elements extending outside viewport: {res['clipped']}"


def audit_mobile_nav(page: Page, width: int = 320) -> dict[str, Any]:
    """Verify mobile bottom navigation legibility, non-truncation, and touch target sizes."""
    return page.evaluate(
        """(vpWidth) => {
          const issues = [];
          const desktopNav = document.querySelector('nav[aria-label="Main Navigation"]');
          if (desktopNav) {
            const dcs = getComputedStyle(desktopNav);
            const dr = desktopNav.getBoundingClientRect();
            if (dcs.display !== 'none' && dr.height > 0) {
              issues.push(`Desktop nav visible at ${vpWidth}px (height=${Math.round(dr.height)})`);
            }
          }
          const mobNav = document.querySelector('nav[aria-label="Mobile Navigation"], nav.svara-mobile-nav');
          if (!mobNav) {
            issues.push('Mobile navigation element not found');
            return { issues, itemCount: 0 };
          }
          const mcs = getComputedStyle(mobNav);
          const mr = mobNav.getBoundingClientRect();
          if (mcs.display === 'none' || mr.height === 0) {
            issues.push(`Mobile navigation hidden at ${vpWidth}px`);
            return { issues, itemCount: 0 };
          }
          const items = Array.from(mobNav.querySelectorAll('a, button')).filter(el => {
            const cs = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return cs.display !== 'none' && r.width > 0 && r.height > 0;
          });
          if (items.length > 6) {
            issues.push(`Too many primary mobile nav items (${items.length} > 6) — cramped bar`);
          }
          const rects = [];
          for (const el of items) {
            const r = el.getBoundingClientRect();
            const label = el.querySelector('span:last-child, .svara-tab-label') || el;
            const lcs = getComputedStyle(label);
            const fontSize = parseFloat(lcs.fontSize || '0');
            const text = (label.innerText || el.innerText || '').trim();
            if (r.width < 44 || r.height < 44) {
              issues.push(`Nav target '${text}' too small: ${Math.round(r.width)}x${Math.round(r.height)} (<44px)`);
            }
            if (fontSize < 11.5) {
              issues.push(`Nav label '${text}' fontSize too small: ${fontSize.toFixed(2)}px (<12px)`);
            }
            if (label.scrollWidth > label.clientWidth + 1) {
              issues.push(`Nav label '${text}' truncated: scrollWidth=${label.scrollWidth} > clientWidth=${label.clientWidth}`);
            }
            if (r.left < -1 || r.right > vpWidth + 1) {
              issues.push(`Nav item '${text}' outside viewport: [${Math.round(r.left)}..${Math.round(r.right)}]`);
            }
            rects.push({ text, left: r.left, right: r.right, top: r.top, bottom: r.bottom });
          }
          for (let i = 0; i < rects.length; i++) {
            for (let j = i + 1; j < rects.length; j++) {
              const a = rects[i], b = rects[j];
              const xOverlap = Math.min(a.right, b.right) - Math.max(a.left, b.left);
              const yOverlap = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
              if (xOverlap > 2 && yOverlap > 2) {
                issues.push(`Nav overlap between '${a.text}' and '${b.text}'`);
              }
            }
          }
          return { issues, itemCount: items.length };
        }""",
        width,
    )


def audit_bottom_dock_no_overlap(page: Page) -> list[str]:
    """Verify fixed mobile bottom nav never obscures interactive controls in <main>."""
    return page.evaluate(
        """() => {
          const issues = [];
          const mobNav = document.querySelector('nav[aria-label="Mobile Navigation"], nav.svara-mobile-nav');
          if (!mobNav) return issues;
          const mcs = getComputedStyle(mobNav);
          const mr = mobNav.getBoundingClientRect();
          if (mcs.display === 'none' || mr.height === 0) return issues;

          window.scrollTo(0, document.documentElement.scrollHeight);
          const controls = Array.from(document.querySelectorAll('main button, main a[href], main input, main select, main textarea')).filter(el => {
            const cs = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 4 && r.height > 4;
          });
          if (controls.length > 0) {
            const mrAfter = mobNav.getBoundingClientRect();
            let maxBottom = 0;
            let lowestLabel = '';
            for (const c of controls) {
              const r = c.getBoundingClientRect();
              if (r.bottom > maxBottom) {
                maxBottom = r.bottom;
                lowestLabel = (c.innerText || c.getAttribute('aria-label') || c.tagName).trim().slice(0, 30);
              }
            }
            if (maxBottom > mrAfter.top + 2) {
              issues.push(`Lowest main control '${lowestLabel}' bottom=${Math.round(maxBottom)} obscured by mobile nav top=${Math.round(mrAfter.top)}`);
            }
          }
          for (const c of controls.slice(0, 12)) {
            c.scrollIntoView({ block: 'center' });
            const r = c.getBoundingClientRect();
            const cx = r.left + r.width / 2;
            const cy = r.top + r.height / 2;
            const topEl = document.elementFromPoint(cx, cy);
            if (topEl && mobNav.contains(topEl)) {
              const lbl = (c.innerText || c.getAttribute('aria-label') || c.tagName).trim().slice(0, 30);
              issues.push(`Control '${lbl}' covered by mobile nav even when scrolled to center`);
            }
          }
          return issues;
        }"""
    )


def audit_segmented_tabs_unclipped(page: Page) -> list[str]:
    """Verify segmented tabs (/phrases, /decks) fit cleanly without horizontal scroll clipping."""
    return page.evaluate(
        """() => {
          const issues = [];
          const groups = document.querySelectorAll('.svara-segmented, [role="tablist"]');
          for (const g of groups) {
            const gcs = getComputedStyle(g);
            if (gcs.display === 'none') continue;
            if (g.scrollWidth > g.clientWidth + 2) {
              issues.push(`Segmented tab group clipped: scrollWidth=${g.scrollWidth} > clientWidth=${g.clientWidth}`);
            }
            for (const tab of g.querySelectorAll('button, [role="tab"]')) {
              const r = tab.getBoundingClientRect();
              if (r.width === 0) continue;
              if (tab.scrollWidth > tab.clientWidth + 2 || r.right > window.innerWidth + 1) {
                issues.push(`Tab '${(tab.innerText || '').trim()}' clipped at width=${window.innerWidth}`);
              }
            }
          }
          return issues;
        }"""
    )


def audit_reduced_motion_css(page: Page) -> list[dict[str, str]]:
    """Verify CSS transitions and animations are suppressed under prefers-reduced-motion: reduce."""
    return page.evaluate(
        """() => {
          const parseMaxMs = (str) => {
            if (!str) return 0;
            return Math.max(...str.split(',').map(s => {
              const t = s.trim();
              if (t.endsWith('ms')) return parseFloat(t) || 0;
              if (t.endsWith('s')) return (parseFloat(t) || 0) * 1000;
              return 0;
            }));
          };
          const selectors = [
            'a', 'button', '.button', 'nav a', '.svara-visual-stage',
            "[class*='dot']", "[class*='pulse']", "[class*='shine']",
            "[class*='circular']", "[class*='card']", 'progress', "[role='progressbar']"
          ];
          const seen = new Set();
          const violations = [];
          for (const el of document.querySelectorAll(selectors.join(','))) {
            if (seen.has(el)) continue;
            seen.add(el);
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') continue;
            const transMs = parseMaxMs(cs.transitionDuration);
            const animMs = parseMaxMs(cs.animationDuration);
            const animActive = animMs > 2 && cs.animationName !== 'none' && cs.animationPlayState !== 'paused';
            const transActive = transMs > 2 && cs.transitionProperty !== 'none';
            if (animActive || transActive) {
              violations.push({
                tag: el.tagName.toLowerCase(),
                cls: (el.className || '').toString().slice(0, 50),
                transitionDuration: cs.transitionDuration,
                animationDuration: cs.animationDuration,
                animationName: cs.animationName,
              });
            }
          }
          return violations;
        }"""
    )


def capture_voice_visual_frames(page: Page, wait_ms: int = 450) -> tuple[bool, bool, bool]:
    """Return (canvas_changed, svg_changed, screenshot_changed) for button.svara-visual-stage over wait_ms."""
    stage = page.locator("button.svara-visual-stage")
    expect(stage).to_be_visible()
    c0 = page.evaluate("() => document.querySelector('button.svara-visual-stage canvas')?.toDataURL('image/png') || ''")
    s0 = page.evaluate("() => document.querySelector('button.svara-visual-stage svg')?.outerHTML || ''")
    shot0 = stage.screenshot()
    page.wait_for_timeout(wait_ms)
    c1 = page.evaluate("() => document.querySelector('button.svara-visual-stage canvas')?.toDataURL('image/png') || ''")
    s1 = page.evaluate("() => document.querySelector('button.svara-visual-stage svg')?.outerHTML || ''")
    shot1 = stage.screenshot()
    return (bool(c0) and c0 != c1, bool(s0) and s0 != s1, shot0 != shot1)


def audit_focus_visible_contrast(page: Page, max_tabs: int = 12) -> dict[str, Any]:
    """Simulate Tab presses and verify :focus-visible outline/shadow contrast >= 3.0 against backdrop."""
    page.evaluate("() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); document.body.focus(); }")
    checked = 0
    failures: list[dict[str, Any]] = []
    for _ in range(max_tabs):
        page.keyboard.press("Tab")
        page.wait_for_timeout(25)
        info = page.evaluate(
            """() => {
              const el = document.activeElement;
              if (!el || el === document.body || el === document.documentElement) return null;
              const r = el.getBoundingClientRect();
              if (r.width <= 0 || r.height <= 0) return null;
              const cs = getComputedStyle(el);
              const isFocusVis = el.matches(':focus-visible');
              const outlineW = parseFloat(cs.outlineWidth || '0');
              const hasOutline = cs.outlineStyle !== 'none' && outlineW >= 2;
              const hasShadow = cs.boxShadow && cs.boxShadow !== 'none';
              const parseColor = (str) => {
                if (!str || str === 'transparent') return null;
                const m = str.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\s*\\)/i);
                if (m) return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] ? parseFloat(m[4]) : 1];
                return null;
              };
              let ringColor = hasOutline ? parseColor(cs.outlineColor) : null;
              if (!ringColor && hasShadow) {
                const m = cs.boxShadow.match(/rgba?\\([^)]+\\)/i);
                if (m) ringColor = parseColor(m[0]);
              }
              let pBg = [255, 255, 255];
              let cur = el.parentElement;
              while (cur) {
                const pcs = getComputedStyle(cur);
                const c = parseColor(pcs.backgroundColor);
                if (c && c[3] >= 0.9) { pBg = c.slice(0, 3); break; }
                cur = cur.parentElement;
              }
              return {
                tag: el.tagName.toLowerCase(),
                text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 40),
                isFocusVis,
                hasIndicator: hasOutline || hasShadow,
                outlineStyle: cs.outlineStyle,
                outlineWidth: cs.outlineWidth,
                ringColor,
                pBg,
              };
            }"""
        )
        if not info:
            continue
        checked += 1
        if not info["hasIndicator"]:
            failures.append({"reason": "no focus indicator", **info})
            continue
        if info["ringColor"]:
            rc = (info["ringColor"][0], info["ringColor"][1], info["ringColor"][2])
            bg = (info["pBg"][0], info["pBg"][1], info["pBg"][2])
            cr = contrast_ratio(rc, bg)
            if cr < 2.98:
                failures.append({"reason": f"focus ring contrast {cr:.2f} < 3.0", "ratio": round(cr, 2), **info})
    return {"checked": checked, "failures": failures}


def assert_no_non_button_data_scan(page: Page) -> None:
    count = page.locator("[data-scan]:not(button)").count()
    assert count == 0, f"Found {count} [data-scan] elements that are not <button> (ignored by useSwitch)"
