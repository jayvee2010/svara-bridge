"""Tier 2: Boundary & Corner Case tests (>=50 tests, 5 per feature area F1-F10)."""
from __future__ import annotations

import re

from playwright.sync_api import expect

from helpers import (
    ROUTES,
    TestContext,
    activate_dark_mode,
    assert_clean_errors,
    assert_no_non_button_data_scan,
    assert_zero_horizontal_overflow,
    audit_bottom_dock_no_overlap,
    audit_focus_visible_contrast,
    audit_mobile_nav,
    audit_no_ai_slop,
    audit_no_nested_shadows,
    audit_pointer_sweep_no_3d,
    audit_reduced_motion_css,
    audit_segmented_tabs_unclipped,
    audit_wcag_contrast,
    capture_voice_visual_frames,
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
# F1: Style Guide Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F1", "style_guide_mobile_320_no_overflow")
def t2_f1_style_guide_mobile_320_no_overflow(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=320, height=780, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        assert_zero_horizontal_overflow(page, "320px style-guide.html")
    finally:
        c.close()


@register_test(2, "F1", "style_guide_focus_visible_contrast")
def t2_f1_style_guide_focus_visible_contrast(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        res = audit_focus_visible_contrast(page, max_tabs=10)
        assert res["checked"] >= 2, "Style guide has fewer than 2 focusable controls"
        assert not res["failures"], f"Style guide focus contrast failures: {res['failures']}"
    finally:
        c.close()


@register_test(2, "F1", "style_guide_disabled_button_contrast")
def t2_f1_style_guide_disabled_button_contrast(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        assert page.locator("button:disabled").count() >= 1, "Style guide should document a disabled button state"
        res = audit_wcag_contrast(page, ["button:disabled", ".button:disabled"])
        assert not res["violations"], f"Style guide disabled button contrast failures: {res['violations']}"
    finally:
        c.close()


@register_test(2, "F1", "style_guide_empty_and_long_input_boundary")
def t2_f1_style_guide_empty_and_long_input_boundary(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=320, height=780, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        inp = page.locator("input[type='text'], input:not([type]), textarea").first
        expect(inp).to_be_visible()
        inp.fill("")
        assert inp.input_value() == ""
        long_str = "सोमवार " * 25
        inp.fill(long_str)
        assert_zero_horizontal_overflow(page, "320px style-guide long input")
    finally:
        c.close()


@register_test(2, "F1", "style_guide_dark_mode_focus_contrast")
def t2_f1_style_guide_dark_mode_focus_contrast(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        goto_settled(page, uri)
        activate_dark_mode(page)
        res = audit_focus_visible_contrast(page, max_tabs=8)
        assert not res["failures"], f"Style guide dark-mode focus contrast failures: {res['failures']}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F2: Live Routes & Shell Health Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F2", "unknown_route_graceful_fallback")
def t2_f2_unknown_route_graceful_fallback(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        goto_settled(page, f"{ctx.origin}/unknown-route-e2e")
        expect(page.locator("#root")).not_to_be_empty()
        assert_clean_errors(pe, ce, bad, "/unknown-route-e2e")
    finally:
        c.close()


@register_test(2, "F2", "desk_invalid_room_hash_graceful")
def t2_f2_desk_invalid_room_hash_graceful(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c.new_page()
        pe = []
        page.on("pageerror", lambda e: pe.append(str(e)))
        goto_settled(page, f"{ctx.origin}/desk#room=bad_room&invite=bad_token", is_ws_room=True)
        page.wait_for_timeout(400)
        expect(page.locator("#root")).not_to_be_empty()
        assert not pe, f"Page error on invalid desk invite: {pe}"
    finally:
        c.close()


@register_test(2, "F2", "direct_deep_link_reload_all_routes")
def t2_f2_direct_deep_link_reload_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe, ce, bad = [], [], []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            resp = page.reload(wait_until="networkidle", timeout=30000)
            assert resp is not None and resp.status == 200, f"Reload {route} returned {resp.status if resp else None}"
            expect(page.locator("#root")).not_to_be_empty()
        assert_clean_errors(pe, ce, bad, "deep-link reload")
    finally:
        c.close()


@register_test(2, "F2", "corrupted_localstorage_graceful_recovery")
def t2_f2_corrupted_localstorage_graceful_recovery(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        pe = []
        page.on("pageerror", lambda e: pe.append(str(e)))
        page.add_init_script(
            """() => {
              localStorage.setItem('svara.patient.timing', '{bad json');
              localStorage.setItem('svara.user.aliases.v1', 'not-an-array');
              localStorage.setItem('svara.user.phrases.v1', '{broken');
            }"""
        )
        for route in ("/patient", "/profile", "/phrases"):
            goto_settled(page, f"{ctx.origin}{route}")
            expect(page.locator("#root")).not_to_be_empty()
        assert not pe, f"Corrupted localStorage triggered uncaught error: {pe}"
    finally:
        c.close()


@register_test(2, "F2", "zero_empty_placeholder_widgets")
def t2_f2_zero_empty_placeholder_widgets(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            res = page.evaluate(
                """() => {
                  const bad = [];
                  for (const h of document.querySelectorAll('h1, h2')) {
                    if (getComputedStyle(h).display !== 'none' && !(h.innerText || '').trim()) {
                      bad.push(`empty ${h.tagName}`);
                    }
                  }
                  const txt = document.body.innerText;
                  if (/\\b(lorem ipsum|coming soon|tbd)\\b/i.test(txt)) {
                    bad.push('placeholder copy present');
                  }
                  return bad;
                }"""
            )
            assert not res, f"{route} placeholder issues: {res}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F3: Anti-AI-Slop Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F3", "patient_private_review_state_no_ai_slop")
def t2_f3_patient_private_review_state_no_ai_slop(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        expect(page.get_by_text("Offer open")).to_be_visible()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        expect(page.get_by_role("heading", name="Private review")).to_be_visible()
        hits = audit_no_ai_slop(page) + audit_no_nested_shadows(page) + audit_pointer_sweep_no_3d(page)
        assert not hits, f"AI-slop in Private Review state: {hits}"
    finally:
        c.close()


@register_test(2, "F3", "voice_enrolled_state_no_ai_slop")
def t2_f3_voice_enrolled_state_no_ai_slop(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        page.add_init_script(
            """() => {
              localStorage.setItem('svara.personalVoice.v1', JSON.stringify({
                profileId: 'dummy-e2e-profile',
                label: 'Test Voice',
                createdAt: '2026-11-30T00:00:00Z'
              }));
            }"""
        )
        goto_settled(page, f"{ctx.origin}/voice")
        hits = audit_no_ai_slop(page) + audit_no_nested_shadows(page)
        assert not hits, f"AI-slop in enrolled /voice state: {hits}"
    finally:
        c.close()


@register_test(2, "F3", "onboarding_modal_no_ai_slop_or_tilt")
def t2_f3_onboarding_modal_no_ai_slop_or_tilt(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="✧ Guided Tour").click()
        expect(page.locator("[role='dialog']")).to_be_visible()
        hits = audit_no_ai_slop(page) + audit_pointer_sweep_no_3d(page)
        assert not hits, f"AI-slop inside OnboardingModal: {hits}"
    finally:
        c.close()


@register_test(2, "F3", "consistent_svg_icon_strokes")
def t2_f3_consistent_svg_icon_strokes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        issues = page.evaluate(
            """() => {
              const probs = [];
              for (const svg of document.querySelectorAll('nav svg, main svg')) {
                const r = svg.getBoundingClientRect();
                if (r.width === 0 || r.width > 48) continue;
                const sw = svg.getAttribute('stroke-width') || getComputedStyle(svg).strokeWidth;
                if (sw && parseFloat(sw) > 2.6) {
                  probs.push(`heavy svg strokeWidth=${sw}`);
                }
              }
              return probs;
            }"""
        )
        assert not issues, f"Inconsistent SVG icon strokes: {issues}"
    finally:
        c.close()


@register_test(2, "F3", "standalone_draft_and_lab_comparison_no_nested_shadows")
def t2_f3_standalone_draft_and_lab_comparison_no_nested_shadows(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_assist_route(page)
        stub_transcribe_route(
            page,
            [{"raw_text": "सोमवार चार बजे", "audio_ms": 800}, {"raw_text": "सोमवार चार बजे शाम को", "audio_ms": 2200}],
        )
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Write a message").click()
        page.get_by_role("textbox", name="Message", exact=True).fill("सोमवार चार बजे")
        page.get_by_role("button", name="AI clarity assist (Private)").click()
        expect(page.get_by_text("PRIVATE CLARITY SUGGESTION")).to_be_visible()
        assert not audit_no_nested_shadows(page), "Nested shadows in /patient standalone assist"

        goto_settled(page, f"{ctx.origin}/lab")
        page.get_by_role("button", name="Compare sample recording").click()
        expect(page.get_by_text("Comparison complete.")).to_be_visible(timeout=30000)
        assert not audit_no_nested_shadows(page), "Nested shadows in /lab comparison cards"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F4: Semantic Color Separation Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F4", "dark_mode_semantic_hue_separation")
def t2_f4_dark_mode_semantic_hue_separation(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        activate_dark_mode(page)
        p_rgb = element_bg_rgb(page.get_by_role("button", name="Call my clinic"))
        assert is_emerald_hue(p_rgb), f"Dark mode primary CTA expected Emerald/Teal, got {p_rgb}"

        goto_settled(page, f"{ctx.origin}/sos")
        s_rgb = element_bg_rgb(page.get_by_role("button", name="RING CAREGIVER CHIME"))
        assert is_crimson_hue(s_rgb), f"/sos emergency CTA expected Crimson, got {s_rgb}"
        dist = hue_distance_deg(rgb_to_hsl_deg(*p_rgb)[0], rgb_to_hsl_deg(*s_rgb)[0])
        assert dist >= 120.0, f"Dark mode semantic hue separation {dist:.1f}° < 120°"
    finally:
        c.close()


@register_test(2, "F4", "sos_stop_chime_and_urgent_speak_crimson")
def t2_f4_sos_stop_chime_and_urgent_speak_crimson(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/sos")
        urgent_speak = page.locator("section.svara-sos-stage button", has_text="Speak").first
        expect(urgent_speak).to_be_visible()
        assert is_crimson_hue(element_bg_rgb(urgent_speak)), "/sos urgent Speak button must be Crimson"

        page.get_by_role("button", name="RING CAREGIVER CHIME").click()
        stop_btn = page.get_by_role("button", name="STOP CAREGIVER CHIME")
        expect(stop_btn).to_be_visible()
        assert is_crimson_hue(element_bg_rgb(stop_btn)), "STOP CAREGIVER CHIME must be Crimson"
    finally:
        c.close()


@register_test(2, "F4", "patient_private_review_approve_emerald_not_crimson")
def t2_f4_patient_private_review_approve_emerald_not_crimson(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        page.get_by_role("button", name="Afternoon or evening").click()
        page.get_by_role("button", name="I reviewed the caption").click()
        approve = page.get_by_role("button", name="Approve and send")
        expect(approve).to_be_enabled()
        rgb = element_bg_rgb(approve)
        assert is_emerald_hue(rgb) and not is_crimson_hue(rgb), f"'Approve and send' must be Emerald, got {rgb}"
    finally:
        c.close()


@register_test(2, "F4", "voice_delete_confirmation_crimson_only")
def t2_f4_voice_delete_confirmation_crimson_only(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        page.add_init_script(
            """() => {
              localStorage.setItem('svara.personalVoice.v1', JSON.stringify({
                profileId: 'dummy-e2e-profile',
                label: 'Test Voice',
                createdAt: '2026-11-30T00:00:00Z'
              }));
            }"""
        )
        goto_settled(page, f"{ctx.origin}/voice")
        for btn in page.locator("main button.primary").all():
            if btn.is_visible():
                assert not is_crimson_hue(element_bg_rgb(btn)), "Non-destructive /voice .primary button cannot be Crimson"
        del_btn = page.get_by_role("button", name=re.compile(r"Delete", re.I)).first
        if del_btn.count() > 0 and del_btn.is_visible():
            style_str = del_btn.evaluate("el => `${getComputedStyle(el).color} ${getComputedStyle(el).backgroundColor} ${getComputedStyle(el).borderColor}`")
            nums = re.findall(r"rgba?\(\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)", style_str)
            assert any(is_crimson_hue((float(r), float(g), float(b))) for r, g, b in nums), (
                f"/voice Delete control lacks crimson destructive styling: {style_str}"
            )
    finally:
        c.close()


@register_test(2, "F4", "mobile_320_sos_tab_distinct_from_talk_tab")
def t2_f4_mobile_320_sos_tab_distinct_from_talk_tab(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        mob_nav = page.locator('nav[aria-label="Mobile Navigation"], nav.svara-mobile-nav')
        sos_tab = mob_nav.locator('a[href="/sos"]').first
        expect(sos_tab).to_be_visible()
        sos_colors = sos_tab.evaluate("el => `${getComputedStyle(el).color} ${getComputedStyle(el).backgroundColor}`")
        nums = re.findall(r"rgba?\(\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)", sos_colors)
        assert any(is_crimson_hue((float(r), float(g), float(b))) for r, g, b in nums), (
            f"Mobile 320px SOS nav tab lacks crimson emergency distinction: {sos_colors}"
        )
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F5: Core Workflow Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F5", "patient_stale_turn_id_rejected")
def t2_f5_patient_stale_turn_id_rejected(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_transcribe_route(page, [None])
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use sample recording").click()
        expect(page.get_by_role("alert")).to_contain_text("different recording")
        expect(page.get_by_role("heading", name="Private review")).to_have_count(0)
    finally:
        c.close()


@register_test(2, "F5", "patient_stale_offer_invalidates_review_checkbox")
def t2_f5_patient_stale_offer_invalidates_review_checkbox(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        stub_transcribe_route(patient, [{"raw_text": "Haan, lekin Monday ko doctor Sharma hain"}])
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)

        desk.get_by_role("button", name="Send offer").click()
        expect(patient.get_by_text("Offer open", exact=True)).to_be_visible()
        patient.get_by_role("button", name="Use sample recording").click()
        patient.get_by_role("button", name="I reviewed the caption").click()
        approve = patient.get_by_role("button", name="Approve and send")
        expect(approve).to_be_enabled()

        desk.get_by_label("Time in India").fill("10:00")
        desk.get_by_role("button", name="Send offer").click()
        expect(patient.get_by_text("The clinic changed the offer.", exact=False)).to_be_visible()
        expect(approve).to_be_disabled()
    finally:
        cp.close()
        cd.close()


@register_test(2, "F5", "patient_spoken_gate_rejects_single_word_noise")
def t2_f5_patient_spoken_gate_rejects_single_word_noise(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        stub_transcribe_route(
            patient,
            [
                {"raw_text": "Monday ko doctor se milna hai"},
                {"raw_text": "हाँ"},
            ],
        )
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)

        desk.get_by_role("button", name="Send offer").click()
        patient.get_by_role("button", name="Use sample recording").click()
        patient.get_by_role("button", name="I reviewed the caption").click()
        patient.wait_for_timeout(350)
        patient.get_by_role("button", name="Speak approval (hands-free)").click()
        finish = patient.get_by_role("button", name="Finish recording")
        expect(finish).to_be_visible()
        patient.wait_for_timeout(200)
        finish.click()
        expect(patient.get_by_role("alert")).to_contain_text("Spoken confirmation unclear")
        expect(desk.get_by_text("Patient", exact=True)).to_have_count(0)
    finally:
        cp.close()
        cd.close()


@register_test(2, "F5", "phrases_empty_search_and_restore_boundary")
def t2_f5_phrases_empty_search_and_restore_boundary(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/phrases")
        search = page.get_by_label("Search phrases")
        search.fill("zzzz_nonexistent_phrase_999")
        expect(page.get_by_role("button", name="Speak aloud")).to_have_count(0)
        search.fill("")
        expect(page.get_by_role("button", name="Speak aloud").first).to_be_visible()
    finally:
        c.close()


@register_test(2, "F5", "profile_reset_preserves_personal_voice_key")
def t2_f5_profile_reset_preserves_personal_voice_key(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        page.add_init_script(
            """() => {
              localStorage.setItem('svara.personalVoice.v1', 'keep-voice-sentinel');
              localStorage.setItem('svara.patient.timing', JSON.stringify({version: 1, waitMs: 2700}));
            }"""
        )
        goto_settled(page, f"{ctx.origin}/profile")
        expect(page.locator("select").first).to_have_value("2700")
        page.on("dialog", lambda d: d.accept())
        page.get_by_role("button", name="Reset local data & preferences").click()
        assert page.evaluate("localStorage.getItem('svara.personalVoice.v1')") == "keep-voice-sentinel"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F6: Mobile 320px / 375px Layout & Nav Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F6", "mobile_320_bottom_dock_no_overlap_all_routes")
def t2_f6_mobile_320_bottom_dock_no_overlap_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        failures = {}
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            hits = audit_bottom_dock_no_overlap(page)
            if hits:
                failures[route] = hits
        assert not failures, f"320px bottom-dock overlap obscuring interactive controls: {failures}"
    finally:
        c.close()


@register_test(2, "F6", "mobile_320_segmented_tabs_unclipped_phrases_and_decks")
def t2_f6_mobile_320_segmented_tabs_unclipped_phrases_and_decks(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        failures = {}
        for route in ("/phrases", "/decks"):
            goto_settled(page, f"{ctx.origin}{route}")
            hits = audit_segmented_tabs_unclipped(page)
            if hits:
                failures[route] = hits
        assert not failures, f"320px segmented tab clipping: {failures}"
    finally:
        c.close()


@register_test(2, "F6", "mobile_320_inputs_selects_and_multiline_buttons")
def t2_f6_mobile_320_inputs_selects_and_multiline_buttons(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        failures = []
        for route in ("/patient", "/phrases", "/profile", "/desk"):
            goto_settled(page, f"{ctx.origin}{route}")
            if route == "/patient":
                page.get_by_role("button", name="Write a message").click()
            issues = page.evaluate(
                """() => {
                  const probs = [];
                  for (const el of document.querySelectorAll('input:not([type="checkbox"]):not([type="radio"]):not([type="file"]), select, textarea')) {
                    const cs = getComputedStyle(el);
                    if (cs.display === 'none') continue;
                    const r = el.getBoundingClientRect();
                    if (r.width === 0) continue;
                    if (r.left < -1 || r.right > window.innerWidth + 1) probs.push(`clipped input ${el.tagName}`);
                    if (r.height < 44) probs.push(`short input ${el.tagName} h=${Math.round(r.height)}`);
                    if (parseFloat(cs.fontSize) < 15) probs.push(`small input font ${cs.fontSize}`);
                  }
                  for (const b of document.querySelectorAll('main button')) {
                    const cs = getComputedStyle(b);
                    if (cs.display === 'none') continue;
                    const r = b.getBoundingClientRect();
                    if (r.height > 56 && parseFloat(cs.borderTopLeftRadius || '0') > 24) {
                      probs.push(`multi-line capsule button '${b.innerText.trim().slice(0,20)}' h=${Math.round(r.height)} rad=${cs.borderTopLeftRadius}`);
                    }
                  }
                  return probs;
                }"""
            )
            failures.extend(f"{route}: {x}" for x in issues)
        assert not failures, f"320px input/button geometry issues: {failures}"
    finally:
        c.close()


@register_test(2, "F6", "mobile_320_modals_fit_viewport")
def t2_f6_mobile_320_modals_fit_viewport(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="✧ Guided Tour").click()
        for step in range(5):
            dlg = page.locator("[role='dialog']")
            expect(dlg).to_be_visible()
            ov = dlg.evaluate(
                """(el) => {
                  const r = el.getBoundingClientRect();
                  return r.left < -1 || r.right > window.innerWidth + 1 || el.scrollWidth > el.clientWidth + 2;
                }"""
            )
            assert not ov, f"OnboardingModal step {step+1} overflows 320px viewport"
            if step < 4:
                page.locator("[role='dialog'] button.primary").click()
        page.get_by_role("button", name="Enter SvaraBridge").click()

        goto_settled(page, f"{ctx.origin}/phrases")
        page.get_by_role("button", name="+ Add phrase").click()
        dlg = page.locator("[role='dialog']")
        expect(dlg).to_be_visible()
        ov = dlg.evaluate("el => el.getBoundingClientRect().right > window.innerWidth + 1 || el.scrollWidth > el.clientWidth + 2")
        assert not ov, "/phrases Add phrase modal overflows 320px viewport"
    finally:
        c.close()


@register_test(2, "F6", "mobile_320_nav_all_tabs_contrast_and_44px")
def t2_f6_mobile_320_nav_all_tabs_contrast_and_44px(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        nav_audit = audit_mobile_nav(page, width=320)
        assert not nav_audit["issues"], f"320px mobile nav issues: {nav_audit['issues']}"
        wcag = audit_wcag_contrast(page, ['nav[aria-label="Mobile Navigation"] a', 'nav[aria-label="Mobile Navigation"] button', '.svara-mobile-nav a', '.svara-mobile-nav button'])
        assert not wcag["violations"], f"320px mobile nav WCAG contrast failures: {wcag['violations']}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F7: WCAG AA Contrast Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F7", "disabled_buttons_contrast_aa")
def t2_f7_disabled_buttons_contrast_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/voice")
        res_v = audit_wcag_contrast(page, ["button:disabled", ".button:disabled"])
        assert not res_v["violations"], f"/voice disabled button contrast violations: {res_v['violations']}"

        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        res_p = audit_wcag_contrast(page, ["button:disabled", ".button:disabled"])
        assert not res_p["violations"], f"/patient Private Review disabled button contrast violations: {res_p['violations']}"
    finally:
        c.close()


@register_test(2, "F7", "focus_visible_contrast_across_all_surfaces")
def t2_f7_focus_visible_contrast_across_all_surfaces(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        failures = {}
        for route in ("/patient", "/sos", "/profile", "/desk"):
            goto_settled(page, f"{ctx.origin}{route}")
            res = audit_focus_visible_contrast(page, max_tabs=12)
            if res["failures"]:
                failures[route] = res["failures"][:4]
        assert not failures, f":focus-visible contrast failures across surfaces: {failures}"
    finally:
        c.close()


@register_test(2, "F7", "alert_and_status_banners_contrast_aa")
def t2_f7_alert_and_status_banners_contrast_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_transcribe_route(page, [None])
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use sample recording").click()
        expect(page.get_by_role("alert")).to_be_visible()
        res = audit_wcag_contrast(page, ['[role="alert"]', '[role="status"]'])
        assert not res["violations"], f"Alert/status banner WCAG violations: {res['violations']}"
    finally:
        c.close()


@register_test(2, "F7", "profile_cadence_and_lab_comparison_contrast")
def t2_f7_profile_cadence_and_lab_comparison_contrast(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/profile")
        res_prof = audit_wcag_contrast(page)
        assert not res_prof["violations"], f"/profile WCAG violations: {res_prof['violations'][:5]}"

        stub_transcribe_route(page, [{"raw_text": "test 1", "audio_ms": 800}, {"raw_text": "test 2", "audio_ms": 2000}])
        goto_settled(page, f"{ctx.origin}/lab")
        page.get_by_role("button", name="Compare sample recording").click()
        expect(page.get_by_text("Comparison complete.")).to_be_visible(timeout=30000)
        res_lab = audit_wcag_contrast(page)
        assert not res_lab["violations"], f"/lab post-comparison WCAG violations: {res_lab['violations'][:5]}"
    finally:
        c.close()


@register_test(2, "F7", "mobile_320_dark_mode_contrast_aa")
def t2_f7_mobile_320_dark_mode_contrast_aa(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        failures = {}
        for route in ("/patient", "/phrases", "/decks", "/sos"):
            goto_settled(page, f"{ctx.origin}{route}")
            activate_dark_mode(page)
            res = audit_wcag_contrast(page)
            if res["violations"]:
                failures[route] = res["violations"][:4]
        assert not failures, f"320px dark-mode WCAG violations: {failures}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F8: Reduced Motion Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F8", "voice_visual_static_during_active_recording")
def t2_f8_voice_visual_static_during_active_recording(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        stage = page.locator("button.svara-visual-stage")
        stage.focus()
        page.keyboard.press("Enter")
        expect(page.get_by_text("Listening. Take your time.")).to_be_visible(timeout=5000)
        page.wait_for_timeout(150)
        canvas_changed, svg_changed, shot_changed = capture_voice_visual_frames(page, wait_ms=450)
        assert not canvas_changed and not svg_changed and not shot_changed, (
            f"VoiceVisual animated during recording under reduced_motion=reduce: "
            f"canvas={canvas_changed}, svg={svg_changed}, shot={shot_changed}"
        )
        page.get_by_role("button", name="Finish recording").click()
    finally:
        c.close()


@register_test(2, "F8", "dynamic_reduced_motion_toggle_mid_session")
def t2_f8_dynamic_reduced_motion_toggle_mid_session(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="no-preference")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(150)
        viols = audit_reduced_motion_css(page)
        assert not viols, f"Dynamic reduced_motion toggle left CSS animations active: {viols[:5]}"
        canvas_changed, svg_changed, shot_changed = capture_voice_visual_frames(page, wait_ms=450)
        assert not canvas_changed and not svg_changed and not shot_changed, (
            "VoiceVisual failed to halt frames after dynamic reduced_motion=reduce toggle"
        )
    finally:
        c.close()


@register_test(2, "F8", "telemetry_and_calibration_reduced_motion")
def t2_f8_telemetry_and_calibration_reduced_motion(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Metrics").click()
        viols = audit_reduced_motion_css(page)
        assert not viols, f"TelemetryBar reduced motion violations: {viols}"
    finally:
        c.close()


@register_test(2, "F8", "mobile_320_more_drawer_reduced_motion")
def t2_f8_mobile_320_more_drawer_reduced_motion(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        mob_nav = page.locator('nav[aria-label="Mobile Navigation"], nav.svara-mobile-nav')
        mob_nav.get_by_role("button", name=re.compile(r"More", re.I)).click()
        viols = audit_reduced_motion_css(page)
        assert not viols, f"320px More drawer reduced motion violations: {viols}"
    finally:
        c.close()


@register_test(2, "F8", "dark_mode_reduced_motion_css")
def t2_f8_dark_mode_reduced_motion_css(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        for route in ("/patient", "/voice"):
            goto_settled(page, f"{ctx.origin}{route}")
            activate_dark_mode(page)
            viols = audit_reduced_motion_css(page)
            assert not viols, f"Dark mode + reduced motion CSS violations on {route}: {viols}"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F9: Switch Scanning & Keyboard Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F9", "no_non_button_data_scan_across_all_routes")
def t2_f9_no_non_button_data_scan_across_all_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        for route in ROUTES:
            goto_settled(page, f"{ctx.origin}{route}")
            assert_no_non_button_data_scan(page)
    finally:
        c.close()


@register_test(2, "F9", "spacebar_in_textarea_isolated_while_scanning")
def t2_f9_spacebar_in_textarea_isolated_while_scanning(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Start scanning").click()
        expect(page.locator("main button.scan")).to_have_count(1)
        page.get_by_role("button", name="Write a message").click()
        box = page.get_by_role("textbox", name="Message", exact=True)
        box.click()
        page.keyboard.type("hello world test")
        assert box.input_value() == "hello world test", f"Spacebar hijacked in textarea: {box.input_value()!r}"
    finally:
        c.close()


@register_test(2, "F9", "switch_scan_coverage_secondary_routes")
def t2_f9_switch_scan_coverage_secondary_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        missing = []
        for route in ("/phrases", "/decks", "/sos", "/profile"):
            goto_settled(page, f"{ctx.origin}{route}")
            scan_btn = page.get_by_role("button", name=re.compile(r"Start.*scanning", re.I))
            if scan_btn.count() == 0 or not scan_btn.first.is_visible():
                missing.append(route)
                continue
            scan_btn.first.click()
            if page.locator("main button.scan").count() != 1:
                missing.append(f"{route} (no button.scan)")
        assert not missing, f"Routes missing working switch-scan toggle: {missing}"
    finally:
        c.close()


@register_test(2, "F9", "saved_phrases_modal_focus_trap_and_escape")
def t2_f9_saved_phrases_modal_focus_trap_and_escape(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Write a message").click()
        trigger = page.get_by_role("button", name="Browse saved phrases")
        trigger.focus()
        page.keyboard.press("Enter")
        dlg = page.locator("[role='dialog'][aria-modal='true']")
        expect(dlg).to_be_visible()
        for _ in range(5):
            page.keyboard.press("Tab")
            inside = page.evaluate("() => Boolean(document.activeElement?.closest('[role=\"dialog\"]'))")
            assert inside, "Focus escaped Saved Phrases modal during Tab traversal"
        page.keyboard.press("Escape")
        expect(dlg).to_have_count(0)
    finally:
        c.close()


@register_test(2, "F9", "skip_to_main_content_link_works")
def t2_f9_skip_to_main_content_link_works(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.keyboard.press("Tab")
        skip_text = page.evaluate("() => (document.activeElement?.innerText || '').trim().toLowerCase()")
        assert "skip" in skip_text and "content" in skip_text, f"First Tab target should be Skip to main content, got {skip_text!r}"
        page.keyboard.press("Enter")
        in_main = page.evaluate("() => Boolean(document.activeElement?.closest('main') || document.activeElement?.tagName === 'MAIN')")
        assert in_main, "Activating Skip to main content did not move focus to <main>"
    finally:
        c.close()


# ---------------------------------------------------------------------------
# F10: Bilingual Communication & Contract Boundaries
# ---------------------------------------------------------------------------


@register_test(2, "F10", "ws_disconnect_reconnect_replay")
def t2_f10_ws_disconnect_reconnect_replay(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        patient.add_init_script(
            """() => {
              const NativeWS = window.WebSocket;
              window.__sockets = [];
              window.WebSocket = class extends NativeWS {
                constructor(url, protocols) {
                  if (protocols !== undefined) super(url, protocols);
                  else super(url);
                  window.__sockets.push(this);
                }
              };
            }"""
        )
        desk = cd.new_page()
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)

        patient.evaluate("window.__sockets[window.__sockets.length - 1].close()")
        desk.get_by_label("Date").fill("2026-12-06")
        desk.get_by_label("Time in India").fill("11:00")
        desk.get_by_role("button", name="Send offer").click()
        expect(patient.locator(".appointment")).to_contain_text("11:00", timeout=10000)
        patient.get_by_role("button", name="Metrics").click()
        expect(patient.get_by_text("drops 1", exact=False)).to_be_visible(timeout=10000)
    finally:
        cp.close()
        cd.close()


@register_test(2, "F10", "ambiguous_hour_disambiguation_and_time_edit")
def t2_f10_ambiguous_hour_disambiguation_and_time_edit(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_transcribe_route(page, [{"raw_text": "Paanch baje nahi. Monday chaar ya saat baje milega?"}])
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use sample recording").click()
        expect(page.get_by_text("Which hour did you mean?")).to_be_visible()
        approve = page.get_by_role("button", name="Approve and send")
        expect(approve).to_be_disabled()
        page.get_by_role("button", name="7 o’clock").click()
        page.get_by_role("button", name="Afternoon or evening").click()
        page.get_by_role("button", name="I reviewed the caption").click()
        expect(approve).to_be_enabled()
        page.get_by_label("Requested time in India").fill("18:30")
        expect(approve).to_be_disabled()
    finally:
        c.close()


@register_test(2, "F10", "non_typing_token_picker_excludes_stopwords")
def t2_f10_non_typing_token_picker_excludes_stopwords(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_transcribe_route(page, [{"raw_text": "Monday ko xyzmukh se baat hai."}])
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use sample recording").click()
        page.get_by_text("Map misheard doctor name without typing").click()
        btn = page.get_by_role("button", name='"xyzmukh" → Dr. Deshmukh')
        expect(btn).to_be_visible()
        btn.click()
        expect(page.get_by_role("textbox", name="Message", exact=True)).to_have_value(
            "Monday ko Dr. Deshmukh se baat hai."
        )
    finally:
        c.close()


@register_test(2, "F10", "clinic_scope_isolation_on_profile")
def t2_f10_clinic_scope_isolation_on_profile(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_label("Phonetic lexicon clinic scope").select_option("pharmacy_only")
        goto_settled(page, f"{ctx.origin}/profile")
        expect(page.get_by_role("heading", name="Communication Profile")).to_be_visible()
    finally:
        c.close()


@register_test(2, "F10", "calibration_h1_and_progressbar_a11y")
def t2_f10_calibration_h1_and_progressbar_a11y(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/profile")
        page.get_by_role("button", name=re.compile(r"Find my pause time")).click()
        expect(page.locator('[role="progressbar"]')).to_be_visible()
        h1_count = page.locator("main h1:visible").count()
        assert h1_count >= 1, "Calibration screen should expose an accessible visible <h1>"
    finally:
        c.close()
