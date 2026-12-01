"""Tier 1: Feature Coverage tests (>=50 tests, 5 per feature area F1-F10)."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from playwright.sync_api import expect

from helpers import (
    ROUTES,
    TestContext,
    activate_dark_mode,
    assert_clean_errors,
    assert_zero_horizontal_overflow,
    audit_bottom_dock_no_overlap,
    audit_focus_visible_contrast,
    audit_mobile_nav,
    audit_no_ai_slop,
    audit_no_nested_shadows,
    audit_pointer_sweep_no_3d,
    audit_reduced_motion_css,
    audit_wcag_contrast,
    capture_voice_visual_frames,
    effective_page_luminance,
    element_bg_rgb,
    goto_settled,
    hue_distance_deg,
    is_crimson_hue,
    is_emerald_hue,
    new_context,
    register_test,
    rgb_to_hsl_deg,
    stub_assist_route,
    stub_speech_route,
    stub_transcribe_route,
    style_guide_uri,
)


# ---------------------------------------------------------------------------
# F1: Style Guide (web/style-guide.html via file://)
# ---------------------------------------------------------------------------


@register_test(1, "F1", "style_guide_file_load_zero_errors")
def t1_f1_file_load_zero_errors(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, uri)
        assert_clean_errors(pe, ce, bad, "style-guide.html")
        expect(page.locator("h1").first).to_be_visible()
        body_text = page.locator("body").inner_text().strip()
        assert len(body_text) > 150, "Style guide body text unexpectedly short"
    finally:
        c.close()


@register_test(1, "F1", "style_guide_light_dark_token_switch")
def t1_f1_light_dark_token_switch(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        light_lum = effective_page_luminance(page)
        assert light_lum > 0.65, f"Style guide default light luminance {light_lum:.3f} <= 0.65"
        mode = activate_dark_mode(page)
        dark_lum = effective_page_luminance(page)
        assert dark_lum < 0.18, f"Style guide dark luminance {dark_lum:.3f} >= 0.18 (via {mode})"
        if mode == "toggle":
            toggles = page.locator("button, [role='switch'], input[type='checkbox'], label")
            for i in range(toggles.count()):
                el = toggles.nth(i)
                if el.is_visible() and any(
                    k in (el.inner_text() or el.get_attribute("aria-label") or "").lower()
                    for k in ("dark", "light", "theme", "mode")
                ):
                    el.click()
                    page.wait_for_timeout(120)
                    break
            restored = effective_page_luminance(page)
            assert restored > 0.65, f"Style guide failed to toggle back to light (lum={restored:.3f})"
    finally:
        c.close()


@register_test(1, "F1", "style_guide_documented_tokens_palette_and_type")
def t1_f1_documented_tokens_palette_and_type(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        audit = page.evaluate(
            """() => {
              const h1 = document.querySelector('h1');
              const h2 = document.querySelector('h2');
              const p = document.querySelector('p');
              const h1Fs = h1 ? parseFloat(getComputedStyle(h1).fontSize) : 0;
              const h2Fs = h2 ? parseFloat(getComputedStyle(h2).fontSize) : 0;
              const pFs = p ? parseFloat(getComputedStyle(p).fontSize) : 0;
              const h1Fam = h1 ? getComputedStyle(h1).fontFamily : '';
              const pFam = p ? getComputedStyle(p).fontFamily : '';
              const radii = new Set();
              for (const el of document.querySelectorAll('button, input, select, textarea, article, section, [class*="card"], [class*="swatch"], [class*="badge"], [class*="pill"]')) {
                const cs = getComputedStyle(el);
                if (cs.display === 'none') continue;
                const r = cs.borderRadius;
                if (r && r !== '0px') radii.add(r);
              }
              let smallestLabel = 999;
              for (const el of document.querySelectorAll('label, small, [class*="kicker"], [class*="caption"], [class*="token"], [class*="label"]')) {
                const cs = getComputedStyle(el);
                if (cs.display === 'none' || !(el.innerText || '').trim()) continue;
                const fs = parseFloat(cs.fontSize || '16');
                if (fs < smallestLabel) smallestLabel = fs;
              }
              return { h1Fs, h2Fs, pFs, h1Fam, pFam, radii: Array.from(radii), smallestLabel, text: document.body.innerText };
            }"""
        )
        assert audit["h1Fs"] > audit["h2Fs"] >= audit["pFs"] >= 14.0, (
            f"Type hierarchy invalid: h1={audit['h1Fs']}, h2={audit['h2Fs']}, p={audit['pFs']}"
        )
        assert audit["smallestLabel"] >= 11.5, f"Smallest documented label {audit['smallestLabel']}px < 12px"
        assert len(audit["radii"]) >= 3, f"Expected >=3 documented radii tokens, got {audit['radii']}"
        assert "#005453" in audit["text"].upper() and "#B91C1C" in audit["text"].upper(), (
            "Style guide must document Emerald (#005453) and Crimson (#B91C1C) tokens"
        )
    finally:
        c.close()


@register_test(1, "F1", "style_guide_interactive_components_functional")
def t1_f1_interactive_components_functional(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        assert page.locator("button").count() >= 3, "Style guide should render button component variants"
        text_input = page.locator("input[type='text'], input:not([type]), textarea").first
        expect(text_input).to_be_visible()
        text_input.fill("Dr. Deshmukh")
        assert text_input.input_value() == "Dr. Deshmukh"

        sel = page.locator("select").first
        if sel.count() > 0 and sel.is_visible():
            opts = sel.locator("option").all_inner_texts()
            assert len(opts) >= 2, "Style guide <select> should provide >=2 options"

        card_info = page.evaluate(
            """() => {
              const cards = document.querySelectorAll('article, [class*="card"]');
              let valid = 0;
              for (const el of cards) {
                const cs = getComputedStyle(el);
                if (cs.display === 'none') continue;
                const bw = parseFloat(cs.borderTopWidth || '0');
                if (bw >= 1) valid++;
              }
              return { total: cards.length, bordered: valid };
            }"""
        )
        assert card_info["bordered"] >= 1, f"Expected flat bordered card specimens, got {card_info}"
    finally:
        c.close()


@register_test(1, "F1", "style_guide_real_svara_copy_and_wcag")
def t1_f1_real_svara_copy_and_wcag(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        text = page.locator("body").inner_text()
        assert "SvaraBridge" in text, "Style guide missing SvaraBridge copy"
        assert re.search(r"[\u0900-\u097F]{2,}", text), "Style guide missing real Devanagari SvaraBridge copy"
        assert not re.search(r"\b(lorem ipsum|dolor sit amet|coming soon)\b", text, re.I), (
            "Style guide contains placeholder Lorem Ipsum copy"
        )
        light_res = audit_wcag_contrast(page)
        assert not light_res["violations"], f"Style guide light WCAG violations: {light_res['violations'][:5]}"
        activate_dark_mode(page)
        dark_res = audit_wcag_contrast(page)
        assert not dark_res["violations"], f"Style guide dark WCAG violations: {dark_res['violations'][:5]}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F2: Live 8 Routes (+ /) Shell & Error-Free Render
# ---------------------------------------------------------------------------


@register_test(1, "F2", "root_and_patient_render_clean")
def t1_f2_root_and_patient_render_clean(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, f"{ctx.origin}/")
        expect(page.locator("#root")).not_to_be_empty()
        expect(page.get_by_role("heading", name="Where would you like to talk?")).to_be_visible()
        expect(page.get_by_role("link", name=re.compile(r"At the clinic"))).to_be_visible()

        goto_settled(page, f"{ctx.origin}/patient")
        expect(page.locator("#root")).not_to_be_empty()
        expect(page.locator("button.svara-visual-stage")).to_be_visible()
        expect(page.locator('nav a[aria-current="page"]').first).to_be_visible()
        assert_clean_errors(pe, ce, bad, "/ and /patient")
    finally:
        c.close()


@register_test(1, "F2", "phrases_and_decks_render_clean")
def t1_f2_phrases_and_decks_render_clean(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, f"{ctx.origin}/phrases")
        expect(page.get_by_role("heading", name="Saved Phrases")).to_be_visible()
        expect(page.get_by_role("button", name="+ Add phrase")).to_be_visible()

        goto_settled(page, f"{ctx.origin}/decks")
        expect(page.get_by_role("heading", name="Situation Decks")).to_be_visible()
        expect(page.get_by_role("button", name="Chest · सीना")).to_be_visible()
        assert_clean_errors(pe, ce, bad, "/phrases and /decks")
    finally:
        c.close()


@register_test(1, "F2", "voice_and_sos_render_clean")
def t1_f2_voice_and_sos_render_clean(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, f"{ctx.origin}/voice")
        expect(page.get_by_role("heading", name="My voice")).to_be_visible()

        goto_settled(page, f"{ctx.origin}/sos")
        expect(page.locator('section[aria-label="Nightstand Emergency Mode"]')).to_be_visible()
        expect(page.get_by_role("button", name="RING CAREGIVER CHIME")).to_be_visible()
        assert_clean_errors(pe, ce, bad, "/voice and /sos")
    finally:
        c.close()


@register_test(1, "F2", "profile_desk_lab_render_clean")
def t1_f2_profile_desk_lab_render_clean(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, f"{ctx.origin}/profile")
        expect(page.get_by_role("heading", name="Communication Profile")).to_be_visible()

        goto_settled(page, f"{ctx.origin}/desk")
        expect(page.get_by_role("heading", name="Demo clinic desk")).to_be_visible()

        goto_settled(page, f"{ctx.origin}/lab")
        expect(page.get_by_role("heading", name="Test the exchange")).to_be_visible()
        assert_clean_errors(pe, ce, bad, "/profile, /desk, /lab")
    finally:
        c.close()


@register_test(1, "F2", "desktop_nav_traversal_all_routes")
def t1_f2_desktop_nav_traversal_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        nav = page.locator('nav[aria-label="Main Navigation"]')
        header = page.locator("header")
        expect(nav).to_be_visible()
        for route in ("/phrases", "/decks", "/voice", "/profile", "/desk", "/lab", "/sos", "/patient"):
            container = header if route == "/sos" else nav
            link = container.locator(f'a[href="{route}"]').first
            expect(link).to_be_visible()
            link.click()
            page.wait_for_timeout(120)
            assert urlsplit(page.url).path == route, f"Expected pathname {route}, got {page.url}"
            expect(container.locator(f'a[href="{route}"][aria-current="page"]')).to_have_count(1)
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F3: Anti-AI-Slop Verification
# ---------------------------------------------------------------------------


@register_test(1, "F3", "no_decorative_grid_or_orbs_across_routes")
def t1_f3_no_decorative_grid_or_orbs_across_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        all_hits = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            hits = [h for h in audit_no_ai_slop(page) if "grid" in h or "orb" in h]
            if hits:
                all_hits[route] = hits
        assert not all_hits, f"Decorative grid/orb AI-slop detected: {all_hits}"
    finally:
        c.close()


@register_test(1, "F3", "no_clickspark_dot_matrix_circular_text_or_liquid_glass")
def t1_f3_no_clickspark_dot_matrix_circular_text_or_liquid_glass(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        all_hits = {}
        for route in ("/patient", "/voice", "/profile", "/lab"):
            goto_settled(page, f"{ctx.origin}{route}")
            hits = audit_no_ai_slop(page)
            if hits:
                all_hits[route] = hits
        assert not all_hits, f"AI-slop chrome detected: {all_hits}"
    finally:
        c.close()


@register_test(1, "F3", "no_3d_card_tilt_on_pointer_sweep")
def t1_f3_no_3d_card_tilt_on_pointer_sweep(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        all_hits = {}
        for route in ("/patient", "/phrases", "/decks", "/voice", "/lab"):
            goto_settled(page, f"{ctx.origin}{route}")
            hits = audit_pointer_sweep_no_3d(page)
            if hits:
                all_hits[route] = hits
        assert not all_hits, f"3D card/button tilt detected on pointer sweep: {all_hits}"
    finally:
        c.close()


@register_test(1, "F3", "no_nested_card_in_card_shadow_stacks")
def t1_f3_no_nested_card_in_card_shadow_stacks(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        all_hits = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            hits = audit_no_nested_shadows(page)
            if hits:
                all_hits[route] = hits
        assert not all_hits, f"Nested card-in-card box-shadow stacks detected: {all_hits}"
    finally:
        c.close()


@register_test(1, "F3", "button_radii_and_styled_inputs_clean")
def t1_f3_button_radii_and_styled_inputs_clean(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        issues = []
        for route in ("/patient", "/desk", "/voice", "/profile"):
            goto_settled(page, f"{ctx.origin}{route}")
            res = page.evaluate(
                """() => {
                  const probs = [];
                  for (const btn of document.querySelectorAll('button.primary, a.button.primary')) {
                    const cs = getComputedStyle(btn);
                    if (cs.display === 'none') continue;
                    const r = btn.getBoundingClientRect();
                    const rad = parseFloat(cs.borderTopLeftRadius || '0');
                    if (r.height > 56 && rad > 24) {
                      probs.push(`tall pill button '${btn.innerText.trim().slice(0,25)}' h=${Math.round(r.height)} rad=${rad}`);
                    }
                  }
                  for (const inp of document.querySelectorAll('input:not([type="checkbox"]):not([type="radio"]):not([type="file"]), select, textarea')) {
                    const cs = getComputedStyle(inp);
                    if (cs.display === 'none') continue;
                    const bw = parseFloat(cs.borderTopWidth || '0');
                    if (bw < 1) {
                      probs.push(`borderless input ${inp.tagName} (${inp.getAttribute('aria-label') || inp.id || ''})`);
                    }
                  }
                  return probs;
                }"""
            )
            issues.extend(f"{route}: {x}" for x in res)
        assert not issues, f"Button radius / input border violations: {issues}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F4: Semantic Color Separation (/sos vs .primary)
# ---------------------------------------------------------------------------


@register_test(1, "F4", "patient_primary_ctas_emerald_not_crimson")
def t1_f4_patient_primary_ctas_emerald_not_crimson(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        for label in ("Call my clinic", "Start speaking"):
            btn = page.get_by_role("button", name=label)
            expect(btn).to_be_visible()
            rgb = element_bg_rgb(btn)
            h, _, _ = rgb_to_hsl_deg(*rgb)
            assert is_emerald_hue(rgb), f"Primary CTA '{label}' expected Emerald hue (145..198), got RGB={rgb} H={h:.1f}°"
            assert not is_crimson_hue(rgb), f"Primary CTA '{label}' collided with Crimson hue!"
    finally:
        c.close()


@register_test(1, "F4", "sos_nav_and_stage_ctas_crimson_separated")
def t1_f4_sos_nav_and_stage_ctas_crimson_separated(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        primary_rgb = element_bg_rgb(page.get_by_role("button", name="Call my clinic"))
        primary_h, _, _ = rgb_to_hsl_deg(*primary_rgb)

        sos_nav = page.locator('header a[href="/sos"]').first
        expect(sos_nav).to_be_visible()
        sos_nav_rgb = element_bg_rgb(sos_nav)
        assert is_crimson_hue(sos_nav_rgb), f"Nav SOS link expected Crimson, got RGB={sos_nav_rgb}"

        goto_settled(page, f"{ctx.origin}/sos")
        ring_btn = page.get_by_role("button", name="RING CAREGIVER CHIME")
        expect(ring_btn).to_be_visible()
        ring_rgb = element_bg_rgb(ring_btn)
        ring_h, _, _ = rgb_to_hsl_deg(*ring_rgb)
        assert is_crimson_hue(ring_rgb), f"RING CAREGIVER CHIME expected Crimson emergency styling, got RGB={ring_rgb} H={ring_h:.1f}°"
        dist = hue_distance_deg(primary_h, ring_h)
        assert dist >= 120.0, f"Semantic hue separation too narrow: ΔH={dist:.1f}° (<120°)"
    finally:
        c.close()


@register_test(1, "F4", "phrases_and_decks_emerald_vs_sos_link")
def t1_f4_phrases_and_decks_emerald_vs_sos_link(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/phrases")
        add_rgb = element_bg_rgb(page.get_by_role("button", name="+ Add phrase"))
        assert is_emerald_hue(add_rgb), f"/phrases '+ Add phrase' expected Emerald, got {add_rgb}"

        goto_settled(page, f"{ctx.origin}/decks")
        chest = page.get_by_role("button", name="Chest · सीना")
        chest.click()
        assert is_emerald_hue(element_bg_rgb(chest)), "Active symptom chip should be Emerald/Teal, not Crimson"
        speak_rgb = element_bg_rgb(page.get_by_role("button", name="Speak to Doctor / Family"))
        assert is_emerald_hue(speak_rgb), f"/decks 'Speak to Doctor / Family' expected Emerald, got {speak_rgb}"
        sos_link_rgb = element_bg_rgb(page.get_by_role("link", name="Open Nightstand SOS"))
        assert is_crimson_hue(sos_link_rgb), f"/decks 'Open Nightstand SOS' expected Crimson, got {sos_link_rgb}"
    finally:
        c.close()


@register_test(1, "F4", "voice_desk_lab_primary_emerald")
def t1_f4_voice_desk_lab_primary_emerald(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/desk")
        open_pat = page.get_by_role("link", name="Open Patient Screen")
        assert is_emerald_hue(element_bg_rgb(open_pat)), "/desk 'Open Patient Screen' expected Emerald"

        goto_settled(page, f"{ctx.origin}/lab")
        cmp_btn = page.get_by_role("button", name="Compare sample recording")
        assert is_emerald_hue(element_bg_rgb(cmp_btn)), "/lab 'Compare sample recording' expected Emerald"

        goto_settled(page, f"{ctx.origin}/voice")
        clinic_btn = page.get_by_role("button", name="Start switch scanning")
        expect(clinic_btn).to_be_visible()
        assert not is_crimson_hue(element_bg_rgb(page.locator("main button.primary").first)), (
            "/voice primary CTA must not use Crimson"
        )
    finally:
        c.close()


@register_test(1, "F4", "profile_primary_emerald_vs_destructive_reset")
def t1_f4_profile_primary_emerald_vs_destructive_reset(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/profile")
        cal_btn = page.get_by_role("button", name=re.compile(r"Find my pause time"))
        expect(cal_btn).to_be_visible()
        cal_rgb = element_bg_rgb(cal_btn)
        assert is_emerald_hue(cal_rgb), f"/profile calibration CTA expected Emerald, got {cal_rgb}"

        reset_btn = page.get_by_role("button", name="Reset local data & preferences")
        expect(reset_btn).to_be_visible()
        reset_style = reset_btn.evaluate(
            """(el) => {
              const cs = getComputedStyle(el);
              return { color: cs.color, bg: cs.backgroundColor, border: cs.borderColor };
            }"""
        )
        # Destructive control must be visibly styled in crimson/red family (border, text, or background)
        combined = f"{reset_style['color']} {reset_style['bg']} {reset_style['border']}"
        nums = re.findall(r"rgba?\(\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)", combined)
        has_red_cue = any(is_crimson_hue((float(r), float(g), float(b))) for r, g, b in nums)
        assert has_red_cue, f"Destructive reset button lacks crimson semantic styling: {reset_style}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F5: Core Route Workflows Preserved
# ---------------------------------------------------------------------------


@register_test(1, "F5", "patient_sample_call_and_private_review")
def t1_f5_patient_sample_call_and_private_review(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        expect(page.get_by_text("Connected. · Simulated clinic desk")).to_be_visible(timeout=5000)
        expect(page.get_by_text("Offer open", exact=True)).to_be_visible()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        expect(page.get_by_role("heading", name="Private review")).to_be_visible()
        expect(page.get_by_role("button", name="Approve and send")).to_be_disabled()
        page.get_by_role("button", name="Afternoon or evening").click()
        page.get_by_role("button", name="I reviewed the caption").click()
        expect(page.get_by_role("button", name="Approve and send")).to_be_enabled()
        page.get_by_role("button", name="Approve and send").click()
        expect(page.get_by_text("Counteroffer sent", exact=True)).to_be_visible()
    finally:
        c.close()


@register_test(1, "F5", "patient_standalone_write_message_and_phrases_modal")
def t1_f5_patient_standalone_write_message_and_phrases_modal(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Write a message").click()
        box = page.get_by_role("textbox", name="Message", exact=True)
        expect(box).to_be_visible()
        box.fill("कृपया सोमवार शाम को मिलें")
        page.get_by_role("button", name="Browse saved phrases").click()
        expect(page.locator("[role='dialog']")).to_be_visible()
        page.locator("[role='dialog'] button").first.click()
        if page.get_by_role("button", name="Cancel draft").is_visible():
            page.get_by_role("button", name="Cancel draft").click()
    finally:
        c.close()


@register_test(1, "F5", "phrases_crud_search_favorite_persistence")
def t1_f5_phrases_crud_search_favorite_persistence(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/phrases")
        page.get_by_role("button", name="+ Add phrase").click()
        expect(page.get_by_text("Create a personal phrase")).to_be_visible()
        dialog = page.locator("[role='dialog']")
        dialog.locator("input, textarea").nth(0).fill("E2E Test Phrase Hindi")
        dialog.locator("input, textarea").nth(1).fill("E2E Test Phrase English")
        page.get_by_role("button", name="Save to library").click()

        search = page.get_by_label("Search phrases")
        search.fill("E2E Test Phrase")
        expect(page.get_by_text("E2E Test Phrase English")).to_be_visible()
        page.get_by_role("button", name="Mark favorite").first.click()
        page.get_by_role("button", name="Favorites").click()
        expect(page.get_by_text("E2E Test Phrase English")).to_be_visible()

        page.reload(wait_until="networkidle")
        page.get_by_label("Search phrases").fill("E2E Test Phrase")
        expect(page.get_by_text("E2E Test Phrase English")).to_be_visible()
        page.get_by_role("button", name="Delete").first.click()
    finally:
        c.close()


@register_test(1, "F5", "decks_symptom_composer_and_sos_chime")
def t1_f5_decks_symptom_composer_and_sos_chime(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/decks")
        page.get_by_role("button", name="Chest · सीना").click()
        page.get_by_role("button", name="4", exact=True).click()
        page.get_by_role("button", name="Burning · जलन").click()
        sentence = page.locator(".sentence").inner_text()
        assert "सीने" in sentence and "जलन" in sentence and "4/5" in sentence, f"Unexpected sentence: {sentence}"

        goto_settled(page, f"{ctx.origin}/sos")
        page.get_by_role("button", name="RING CAREGIVER CHIME").click()
        expect(page.get_by_role("button", name="STOP CAREGIVER CHIME")).to_be_visible()
        page.get_by_role("button", name="STOP CAREGIVER CHIME").click()
        expect(page.get_by_role("button", name="RING CAREGIVER CHIME")).to_be_visible()
    finally:
        c.close()


@register_test(1, "F5", "voice_consent_and_lab_health_preserved")
def t1_f5_voice_consent_and_lab_health_preserved(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/voice")
        create_btn = page.get_by_role("button", name="Create my voice")
        expect(create_btn).to_be_disabled()
        expect(page.get_by_label("Reference recordings")).to_be_attached()

        goto_settled(page, f"{ctx.origin}/lab")
        expect(page.locator("dl")).to_contain_text("ready")
        expect(page.locator('audio[src="/api/sample.wav"]')).to_be_attached()
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F6: Mobile 320px / 375px Layout & Nav Legibility
# ---------------------------------------------------------------------------


@register_test(1, "F6", "zero_horizontal_overflow_all_routes_320")
def t1_f6_zero_horizontal_overflow_all_routes_320(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            assert_zero_horizontal_overflow(page, f"320px {route}")
    finally:
        c.close()


@register_test(1, "F6", "mobile_nav_legibility_and_untruncated_320")
def t1_f6_mobile_nav_legibility_and_untruncated_320(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        res = audit_mobile_nav(page, width=320)
        assert not res["issues"], f"Mobile 320px nav legibility failures: {res['issues']}"
    finally:
        c.close()


@register_test(1, "F6", "mobile_more_menu_reaches_secondary_routes_320")
def t1_f6_mobile_more_menu_reaches_secondary_routes_320(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        more_btn = page.locator("header").get_by_role("button", name=re.compile(r"More", re.I))
        expect(more_btn).to_be_visible()
        more_btn.click()
        page.wait_for_timeout(120)
        for route in ("/profile", "/desk", "/lab"):
            link = page.locator(f'a[href="{route}"]:visible').first
            expect(link).to_be_visible()
            box = link.bounding_box()
            assert box is not None and 0 <= box["x"] and box["x"] + box["width"] <= 321, (
                f"Secondary route {route} link clipped at 320px: {box}"
            )
        page.locator('a[href="/profile"]:visible').first.click()
        page.wait_for_timeout(120)
        assert urlsplit(page.url).path == "/profile"
    finally:
        c.close()


@register_test(1, "F6", "mobile_375_workflows_no_overlap")
def t1_f6_mobile_375_workflows_no_overlap(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=375, height=812)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        expect(page.get_by_text("Offer open")).to_be_visible()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        expect(page.get_by_role("heading", name="Private review")).to_be_visible()
        assert_zero_horizontal_overflow(page, "375px Private review")
        overlap = audit_bottom_dock_no_overlap(page)
        assert not overlap, f"375px bottom-dock overlap: {overlap}"
    finally:
        c.close()


@register_test(1, "F6", "tablet_768_layout_integrity")
def t1_f6_tablet_768_layout_integrity(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=768, height=900)
    try:
        page = c.new_page()
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            assert_zero_horizontal_overflow(page, f"768px {route}")
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F7: WCAG AA Computed Contrast (Light & Dark)
# ---------------------------------------------------------------------------


@register_test(1, "F7", "light_mode_primary_buttons_aa")
def t1_f7_light_mode_primary_buttons_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            res = audit_wcag_contrast(page, ["button.primary", "a.button.primary", ".primary"])
            if res["violations"]:
                failures[route] = res["violations"]
        assert not failures, f"WCAG AA primary button contrast failures: {failures}"
    finally:
        c.close()


@register_test(1, "F7", "light_mode_kickers_subtitles_and_badges_aa")
def t1_f7_light_mode_kickers_subtitles_and_badges_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        sels = [
            ".svara-brand-sub",
            ".svara-kicker-label",
            '[class*="kicker"]',
            '[class*="badge"]',
            '[class*="pill"]',
        ]
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            res = audit_wcag_contrast(page, sels)
            if res["violations"]:
                failures[route] = res["violations"]
        assert not failures, f"WCAG AA kicker/subtitle/badge contrast failures: {failures}"
    finally:
        c.close()


@register_test(1, "F7", "light_mode_full_route_sweep_aa")
def t1_f7_light_mode_full_route_sweep_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        for route in ("/patient", "/phrases", "/decks", "/voice", "/profile", "/desk", "/lab"):
            goto_settled(page, f"{ctx.origin}{route}")
            res = audit_wcag_contrast(page)
            if res["violations"]:
                failures[route] = res["violations"][:5]
        assert not failures, f"WCAG AA light-mode contrast violations: {failures}"
    finally:
        c.close()


@register_test(1, "F7", "sos_nightstand_contrast_aa")
def t1_f7_sos_nightstand_contrast_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/sos")
        res = audit_wcag_contrast(page)
        assert not res["violations"], f"/sos WCAG AA contrast violations: {res['violations'][:8]}"
    finally:
        c.close()


@register_test(1, "F7", "dark_mode_live_routes_contrast_aa")
def t1_f7_dark_mode_live_routes_contrast_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        for route in ("/patient", "/phrases", "/decks", "/voice", "/profile", "/desk", "/lab"):
            goto_settled(page, f"{ctx.origin}{route}")
            activate_dark_mode(page)
            res = audit_wcag_contrast(page)
            if res["violations"]:
                failures[route] = res["violations"][:5]
        assert not failures, f"Dark mode WCAG AA contrast violations: {failures}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F8: Reduced Motion (prefers-reduced-motion: reduce)
# ---------------------------------------------------------------------------


@register_test(1, "F8", "css_transitions_animations_disabled_all_routes")
def t1_f8_css_transitions_animations_disabled_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        failures = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            viols = audit_reduced_motion_css(page)
            if viols:
                failures[route] = viols[:5]
        assert not failures, f"Active CSS animations/transitions under reduced_motion=reduce: {failures}"
    finally:
        c.close()


@register_test(1, "F8", "voice_visual_halts_frames_idle")
def t1_f8_voice_visual_halts_frames_idle(ctx: TestContext) -> None:
    # Positive control: with motion allowed, VoiceVisual is rendered cleanly
    c_norm = new_context(ctx.browser, width=1280, height=800, reduced_motion="no-preference")
    try:
        p_norm = c_norm.new_page()
        goto_settled(p_norm, f"{ctx.origin}/patient")
        expect(p_norm.locator("button.svara-visual-stage")).to_be_visible()
    finally:
        c_norm.close()

    c_red = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c_red.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        canvas_changed, svg_changed, shot_changed = capture_voice_visual_frames(page, wait_ms=450)
        assert not canvas_changed and not svg_changed and not shot_changed, (
            f"VoiceVisual mutated under prefers-reduced-motion: reduce "
            f"(canvas={canvas_changed}, svg={svg_changed}, shot={shot_changed})"
        )
    finally:
        c_red.close()


@register_test(1, "F8", "style_guide_reduced_motion")
def t1_f8_style_guide_reduced_motion(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, uri)
        viols = audit_reduced_motion_css(page)
        assert not viols, f"Style guide active animations/transitions under reduced motion: {viols[:5]}"
    finally:
        c.close()


@register_test(1, "F8", "onboarding_and_private_review_reduced_motion")
def t1_f8_onboarding_and_private_review_reduced_motion(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Guided Tour").click()
        expect(page.locator("[role='dialog']")).to_be_visible()
        viols = audit_reduced_motion_css(page)
        assert not viols, f"Onboarding dialog animations under reduced motion: {viols}"
    finally:
        c.close()


@register_test(1, "F8", "sos_and_decks_reduced_motion")
def t1_f8_sos_and_decks_reduced_motion(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/sos")
        page.get_by_role("button", name="RING CAREGIVER CHIME").click()
        viols_sos = audit_reduced_motion_css(page)
        assert not viols_sos, f"/sos active animations under reduced motion: {viols_sos}"
        goto_settled(page, f"{ctx.origin}/decks")
        page.get_by_role("button", name="Chest · सीना").click()
        viols_decks = audit_reduced_motion_css(page)
        assert not viols_decks, f"/decks active animations under reduced motion: {viols_decks}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F9: Switch Scanning (data-scan) & Keyboard Navigation
# ---------------------------------------------------------------------------


@register_test(1, "F9", "patient_switch_scan_cycle_and_space")
def t1_f9_patient_switch_scan_cycle_and_space(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_label("Scan speed").select_option("1400")
        page.get_by_role("button", name="Start scanning").click()
        expect(page.locator("main button.scan")).to_have_count(1)
        page.wait_for_function(
            "() => document.querySelector('main button.scan')?.innerText?.includes('Try a sample call')",
            timeout=6000,
        )
        page.keyboard.press("Space")
        expect(page.get_by_text("Connected. · Simulated clinic desk")).to_be_visible(timeout=5000)
    finally:
        c.close()


@register_test(1, "F9", "voice_studio_switch_scan_active")
def t1_f9_voice_studio_switch_scan_active(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/voice")
        page.get_by_role("button", name="Start switch scanning").click()
        expect(page.locator("main button.scan")).to_have_count(1)
    finally:
        c.close()


@register_test(1, "F9", "voice_visual_keyboard_enter")
def t1_f9_voice_visual_keyboard_enter(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        stage = page.locator("button.svara-visual-stage")
        expect(stage).to_be_visible()
        stage.focus()
        page.keyboard.press("Enter")
        expect(page.get_by_text("Listening. Take your time.")).to_be_visible(timeout=5000)
        page.get_by_role("button", name="Finish recording").click()
    finally:
        c.close()


@register_test(1, "F9", "tab_focus_visible_contrast_all_routes")
def t1_f9_tab_focus_visible_contrast_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            res = audit_focus_visible_contrast(page, max_tabs=8)
            assert res["checked"] >= 1, f"No focusable elements reached via Tab on {route}"
            if res["failures"]:
                failures[route] = res["failures"][:4]
        assert not failures, f":focus-visible indicator/contrast failures: {failures}"
    finally:
        c.close()


@register_test(1, "F9", "onboarding_and_phrases_modal_keyboard_escape")
def t1_f9_onboarding_and_phrases_modal_keyboard_escape(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        tour_btn = page.get_by_role("button", name="Guided Tour")
        tour_btn.focus()
        page.keyboard.press("Enter")
        dialog = page.locator("[role='dialog'][aria-modal='true']")
        expect(dialog).to_be_visible()
        in_dialog = page.evaluate("() => Boolean(document.activeElement?.closest('[role=\"dialog\"]'))")
        assert in_dialog, "Focus did not move inside OnboardingModal dialog on open"
        page.keyboard.press("Escape")
        expect(dialog).to_have_count(0)
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F10: Bilingual Communication Session & Contracts
# ---------------------------------------------------------------------------


@register_test(1, "F10", "quick_dock_bilingual_tts_stubbed")
def t1_f10_quick_dock_bilingual_tts_stubbed(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_speech_route(page)
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="हाँ Yes").click()
        page.wait_for_timeout(300)
        expect(page.get_by_role("alert")).to_have_count(0)
        page.get_by_role("button", name="Metrics").click()
        expect(page.get_by_text(re.compile(r"\d+\s*ms")).first).to_be_visible()
    finally:
        c.close()


@register_test(1, "F10", "ai_clarity_assist_stubbed_apply")
def t1_f10_ai_clarity_assist_stubbed_apply(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_assist_route(page, repaired_text="सोमवार शाम 4 बजे मिल सकते हैं।")
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Write a message").click()
        page.get_by_role("textbox", name="Message", exact=True).fill("सोमवार सोमवार चार बजे")
        page.get_by_role("button", name="AI clarity assist (Private)").click()
        expect(page.get_by_text("PRIVATE CLARITY SUGGESTION")).to_be_visible(timeout=5000)
        page.get_by_role("button", name="Apply suggestion").click()
        expect(page.get_by_role("textbox", name="Message", exact=True)).to_have_value("सोमवार शाम 4 बजे मिल सकते हैं।")
    finally:
        c.close()


@register_test(1, "F10", "patient_desk_two_context_offer_accept_confirm")
def t1_f10_patient_desk_two_context_offer_accept_confirm(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        assert invite
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)
        assert not urlsplit(desk.url).fragment, "Desk invite URL hash must be stripped after join"

        desk.get_by_label("Date").fill("2026-12-03")
        desk.get_by_label("Time in India").fill("16:00")
        desk.get_by_role("button", name="Send offer").click()
        expect(patient.get_by_text("Offer open", exact=True)).to_be_visible()

        patient.get_by_role("button", name="Accept for review").click()
        patient.get_by_role("button", name="I reviewed the caption").click()
        patient.get_by_role("button", name="Approve and send").click()
        expect(patient.get_by_text("Patient accepted · clinic confirmation pending")).to_be_visible()
        desk.get_by_role("button", name="Confirm this appointment").click()
        expect(patient.get_by_text("Confirmed by clinic")).to_be_visible()
    finally:
        cp.close()
        cd.close()


@register_test(1, "F10", "lexicon_auto_map_undo_and_spoken_gate_stubbed")
def t1_f10_lexicon_auto_map_undo_and_spoken_gate_stubbed(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        stub_transcribe_route(
            patient,
            [
                {"raw_text": "Monday ko देसमुख se milna hai.", "processing_ms": 220, "queue_ms": 5},
                {"raw_text": "हाँ भेज दो", "processing_ms": 180, "queue_ms": 0},
            ],
        )
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)

        desk.get_by_role("button", name="Send offer").click()
        expect(patient.get_by_text("Offer open", exact=True)).to_be_visible()

        patient.get_by_role("button", name="Use sample recording").click()
        expect(patient.get_by_text("PERSONAL ALIAS LEXICON APPLIED")).to_be_visible()
        expect(patient.get_by_role("textbox", name="Message", exact=True)).to_have_value(
            "Monday ko Dr. Deshmukh se milna hai."
        )
        patient.get_by_role("button", name="Undo mapping").click()
        expect(patient.get_by_role("textbox", name="Message", exact=True)).to_have_value(
            "Monday ko देसमुख se milna hai."
        )
        patient.get_by_role("button", name="I reviewed the caption").click()
        patient.wait_for_timeout(350)
        patient.get_by_role("button", name="Speak approval (hands-free)").click()
        finish = patient.get_by_role("button", name="Finish recording")
        expect(finish).to_be_visible()
        patient.wait_for_timeout(220)
        finish.click()
        expect(desk.locator(".history li").last.locator("p")).to_have_text("Monday ko देसमुख se milna hai.")
    finally:
        cp.close()
        cd.close()


@register_test(1, "F10", "lab_silero_comparison_stubbed_asr")
def t1_f10_lab_silero_comparison_stubbed_asr(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_transcribe_route(
            page,
            [
                {"raw_text": "सोमवार चार बजे", "audio_ms": 800},
                {"raw_text": "सोमवार चार बजे शाम को", "audio_ms": 2400},
            ],
        )
        goto_settled(page, f"{ctx.origin}/lab")
        page.get_by_role("button", name="Compare sample recording").click()
        expect(page.get_by_text("Comparison complete.")).to_be_visible(timeout=30000)
        clips = page.get_by_text(re.compile(r"^Cut at [0-9.]+ seconds$")).all_text_contents()
        cutoffs = [float(t.split()[2]) for t in clips]
        assert len(cutoffs) == 2 and cutoffs[1] > cutoffs[0], f"Unexpected Silero cutoffs: {cutoffs}"
    finally:
        c.close()
