"""Tier 3: Pairwise Combinatorial Cross-Feature tests (12 tests)."""
from __future__ import annotations

import re

from playwright.sync_api import expect

from helpers import (
    TestContext,
    activate_dark_mode,
    assert_no_non_button_data_scan,
    assert_zero_horizontal_overflow,
    audit_bottom_dock_no_overlap,
    audit_focus_visible_contrast,
    audit_mobile_nav,
    audit_no_ai_slop,
    audit_no_nested_shadows,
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


@register_test(3, "F9+F7", "pw_switch_scan_and_tab_focus_across_routes")
def t3_pw_switch_scan_and_tab_focus_across_routes(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        for route in ("/patient", "/voice", "/phrases", "/decks"):
            goto_settled(page, f"{ctx.origin}{route}")
            assert_no_non_button_data_scan(page)
            res = audit_focus_visible_contrast(page, max_tabs=6)
            assert not res["failures"], f"Focus-visible failures on {route}: {res['failures']}"
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Start scanning").click()
        expect(page.locator("main button.scan")).to_have_count(1)
    finally:
        c.close()


@register_test(3, "F6+F7", "pw_dark_mode_and_mobile_320_layout_contrast")
def t3_pw_dark_mode_and_mobile_320_layout_contrast(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        for route in ("/patient", "/phrases", "/decks", "/profile"):
            goto_settled(page, f"{ctx.origin}{route}")
            activate_dark_mode(page)
            assert_zero_horizontal_overflow(page, f"320px dark {route}")
            nav = audit_mobile_nav(page, width=320)
            assert not nav["issues"], f"320px dark nav issues on {route}: {nav['issues']}"
            wcag = audit_wcag_contrast(page)
            assert not wcag["violations"], f"320px dark WCAG violations on {route}: {wcag['violations'][:4]}"
    finally:
        c.close()


@register_test(3, "F3+F4+F7", "pw_dark_mode_1280_semantic_separation_no_slop")
def t3_pw_dark_mode_1280_semantic_separation_no_slop(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        activate_dark_mode(page)
        assert not audit_no_ai_slop(page), "AI slop present in dark mode /patient"
        p_rgb = element_bg_rgb(page.get_by_role("button", name="Call my clinic"))
        assert is_emerald_hue(p_rgb), f"Dark /patient CTA expected Emerald/Teal, got {p_rgb}"

        goto_settled(page, f"{ctx.origin}/sos")
        s_rgb = element_bg_rgb(page.get_by_role("button", name="RING CAREGIVER CHIME"))
        assert is_crimson_hue(s_rgb), f"/sos emergency CTA expected Crimson, got {s_rgb}"
        assert hue_distance_deg(rgb_to_hsl_deg(*p_rgb)[0], rgb_to_hsl_deg(*s_rgb)[0]) >= 120.0
    finally:
        c.close()


@register_test(3, "F5+F10", "pw_patient_desk_ws_private_review_assist_lexicon")
def t3_pw_patient_desk_ws_private_review_assist_lexicon(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        stub_speech_route(patient)
        stub_assist_route(patient, repaired_text="Monday ko Dr. Deshmukh se 4 PM milna hai.")
        stub_transcribe_route(patient, [{"raw_text": "Monday ko देसमुख se milna hai.", "processing_ms": 210, "queue_ms": 0}])

        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)

        desk.get_by_role("button", name="Send offer").click()
        patient.get_by_role("button", name="Use sample recording").click()
        expect(patient.get_by_text("PERSONAL ALIAS LEXICON APPLIED")).to_be_visible()
        patient.get_by_role("button", name="AI clarity assist (Private)").click()
        expect(patient.get_by_text("PRIVATE CLARITY SUGGESTION")).to_be_visible(timeout=5000)
        patient.get_by_role("button", name="Apply suggestion").click()
        patient.get_by_role("button", name="Read back privately").click()
        approve = patient.get_by_role("button", name="Approve and send")
        expect(approve).to_be_enabled(timeout=5000)
        approve.click()
        expect(desk.locator(".history li").last.locator("p")).to_have_text("Monday ko Dr. Deshmukh se 4 PM milna hai.")
    finally:
        cp.close()
        cd.close()


@register_test(3, "F8+F9", "pw_voice_visual_enter_and_reduced_motion")
def t3_pw_voice_visual_enter_and_reduced_motion(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        stage = page.locator("button.svara-visual-stage")
        stage.focus()
        page.keyboard.press("Enter")
        expect(page.get_by_text("Listening. Take your time.")).to_be_visible(timeout=5000)
        c_chg, s_chg, sh_chg = capture_voice_visual_frames(page, wait_ms=450)
        assert not c_chg and not s_chg and not sh_chg, "VoiceVisual animated during Enter-activated listening under reduced motion"
        page.get_by_role("button", name="Finish recording").click()
    finally:
        c.close()


@register_test(3, "F6+F9", "pw_mobile_320_onboarding_modal_and_escape")
def t3_pw_mobile_320_onboarding_modal_and_escape(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="✧ Guided Tour").click()
        dlg = page.locator("[role='dialog'][aria-modal='true']")
        expect(dlg).to_be_visible()
        assert page.evaluate("() => Boolean(document.activeElement?.closest('[role=\"dialog\"]'))"), (
            "Focus did not enter OnboardingModal at 320px"
        )
        assert not dlg.evaluate("el => el.getBoundingClientRect().right > window.innerWidth + 1")
        page.keyboard.press("Escape")
        expect(dlg).to_have_count(0)
    finally:
        c.close()


@register_test(3, "F1+F6+F7+F8", "pw_style_guide_dark_mode_reduced_motion_320")
def t3_pw_style_guide_dark_mode_reduced_motion_320(ctx: TestContext) -> None:
    uri = style_guide_uri(ctx.repo_root)
    c = new_context(ctx.browser, width=320, height=780, mic=False, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, uri)
        activate_dark_mode(page)
        assert_zero_horizontal_overflow(page, "320px dark reduced-motion style-guide")
        assert not audit_reduced_motion_css(page), "Style guide animations active under reduced motion"
        wcag = audit_wcag_contrast(page)
        assert not wcag["violations"], f"Style guide 320px dark WCAG violations: {wcag['violations'][:4]}"
    finally:
        c.close()


@register_test(3, "F5+F3", "pw_profile_cadence_and_lab_silero_comparison")
def t3_pw_profile_cadence_and_lab_silero_comparison(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        page.add_init_script("() => localStorage.setItem('svara.patient.timing', JSON.stringify({version: 1, waitMs: 2700}))")
        stub_transcribe_route(
            page,
            [
                {"raw_text": "सोमवार चार", "audio_ms": 800},
                {"raw_text": "सोमवार चार बजे", "audio_ms": 2000},
                {"raw_text": "सोमवार चार बजे शाम को", "audio_ms": 2700},
            ],
        )
        goto_settled(page, f"{ctx.origin}/profile")
        expect(page.locator("select").first).to_have_value("2700")
        goto_settled(page, f"{ctx.origin}/lab")
        page.get_by_role("button", name="Compare sample recording").click()
        expect(page.get_by_text("Comparison complete.")).to_be_visible(timeout=30000)
        assert not audit_no_nested_shadows(page), "Nested shadow stacks on /lab after comparison"
    finally:
        c.close()


@register_test(3, "F6+F7+F8+F9", "pw_sos_320_reduced_motion_keyboard_chime")
def t3_pw_sos_320_reduced_motion_keyboard_chime(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780, reduced_motion="reduce")
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/sos")
        assert_zero_horizontal_overflow(page, "320px /sos")
        assert not audit_reduced_motion_css(page), "/sos active animations under reduced motion"
        ring = page.get_by_role("button", name="RING CAREGIVER CHIME")
        ring.focus()
        page.keyboard.press("Enter")
        expect(page.get_by_role("button", name="STOP CAREGIVER CHIME")).to_be_visible()
        wcag = audit_wcag_contrast(page)
        assert not wcag["violations"], f"/sos 320px WCAG violations: {wcag['violations'][:4]}"
        page.get_by_role("button", name="STOP CAREGIVER CHIME").click()
    finally:
        c.close()


@register_test(3, "F5+F6+F9", "pw_phrases_320_add_modal_and_tts_stub")
def t3_pw_phrases_320_add_modal_and_tts_stub(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        stub_speech_route(page)
        goto_settled(page, f"{ctx.origin}/phrases")
        assert not audit_segmented_tabs_unclipped(page), "320px /phrases segmented tabs clipped"
        page.get_by_role("button", name="+ Add phrase").click()
        dlg = page.locator("[role='dialog'][aria-modal='true']")
        expect(dlg).to_be_visible()
        page.keyboard.press("Escape")
        expect(dlg).to_have_count(0)
        page.get_by_role("button", name="Speak aloud").first.click()
        page.wait_for_timeout(200)
        expect(page.get_by_role("alert")).to_have_count(0)
    finally:
        c.close()


@register_test(3, "F4+F5+F6", "pw_decks_320_symptom_composer_and_sos_handoff")
def t3_pw_decks_320_symptom_composer_and_sos_handoff(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/decks")
        assert not audit_segmented_tabs_unclipped(page), "320px /decks segmented tabs clipped"
        chest = page.get_by_role("button", name="Chest · सीना")
        chest.click()
        assert is_emerald_hue(element_bg_rgb(chest))
        sos_link = page.get_by_role("link", name="Open Nightstand SOS")
        assert is_crimson_hue(element_bg_rgb(sos_link))
        sos_link.click()
        page.wait_for_timeout(150)
        expect(page.locator('section[aria-label="Nightstand Emergency Mode"]')).to_be_visible()
        assert_zero_horizontal_overflow(page, "320px /decks -> /sos")
    finally:
        c.close()


@register_test(3, "F2+F6+F7", "pw_desk_320_pair_and_dark_contrast")
def t3_pw_desk_320_pair_and_dark_contrast(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=320, height=780, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)
        assert_zero_horizontal_overflow(desk, "320px paired /desk")
        assert not audit_bottom_dock_no_overlap(desk), "320px /desk bottom-dock overlap"
        activate_dark_mode(desk)
        wcag = audit_wcag_contrast(desk)
        assert not wcag["violations"], f"320px dark /desk WCAG violations: {wcag['violations'][:4]}"
    finally:
        cp.close()
        cd.close()
