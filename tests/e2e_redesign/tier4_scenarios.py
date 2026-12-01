"""Tier 4: Realistic End-to-End User Scenarios (5 scenarios)."""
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
    audit_wcag_contrast,
    goto_settled,
    new_context,
    register_test,
    stub_speech_route,
    stub_transcribe_route,
    style_guide_uri,
)


@register_test(4, "F10", "sc1_bilingual_patient_desk_clinic_session")
def t4_sc1_bilingual_patient_desk_clinic_session(ctx: TestContext) -> None:
    cp = new_context(ctx.browser, width=1280, height=800, mic=True)
    cd = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        patient = cp.new_page()
        desk = cd.new_page()
        pe_p, ce_p, bad_p = [], [], []
        pe_d, ce_d, bad_d = [], [], []
        patient.on("pageerror", lambda e: pe_p.append(str(e)))
        patient.on("console", lambda m: ce_p.append(m.text) if m.type == "error" else None)
        patient.on("response", lambda r: bad_p.append((r.status, r.url)) if r.status >= 500 else None)
        desk.on("pageerror", lambda e: pe_d.append(str(e)))
        desk.on("console", lambda m: ce_d.append(m.text) if m.type == "error" else None)
        desk.on("response", lambda r: bad_d.append((r.status, r.url)) if r.status >= 500 else None)

        stub_speech_route(patient)
        stub_speech_route(desk)
        stub_transcribe_route(
            patient,
            [{"raw_text": "Paanch baje nahi. Monday chaar ya saat baje milega?", "processing_ms": 240, "queue_ms": 0}],
        )

        goto_settled(patient, f"{ctx.origin}/patient")
        patient.get_by_role("button", name="Call my clinic").click()
        invite = patient.get_by_role("link", name="Open clinic desk").get_attribute("href")
        assert invite
        goto_settled(desk, invite, is_ws_room=True)
        expect(desk.get_by_text("Connected.", exact=True)).to_be_visible(timeout=5000)
        assert not urlsplit(desk.url).fragment

        desk.get_by_label("Date").fill("2026-12-04")
        desk.get_by_label("Time in India").fill("17:00")
        desk.get_by_role("button", name="Send offer").click()
        expect(patient.get_by_text("Offer open", exact=True)).to_be_visible()

        patient.get_by_role("button", name="Play clinic offer").click()
        expect(desk.get_by_text("Played", exact=True)).to_be_visible(timeout=5000)

        patient.get_by_role("button", name="Use sample recording").click()
        expect(patient.get_by_text("Which hour did you mean?")).to_be_visible()
        patient.get_by_role("button", name="4 o’clock").click()
        patient.get_by_role("button", name="Afternoon or evening").click()
        patient.get_by_role("button", name="I reviewed the caption").click()
        wording = patient.locator(".sentence").inner_text()
        patient.get_by_role("button", name="Approve and send").click()
        expect(desk.get_by_text("Counteroffer sent", exact=True)).to_be_visible()
        expect(desk.locator(".history li").last.locator("p")).to_have_text(wording)

        desk.get_by_label("Date").fill("2026-12-03")
        desk.get_by_label("Time in India").fill("16:00")
        desk.get_by_role("button", name="Send offer").click()
        patient.get_by_role("button", name="Accept for review").click()
        patient.get_by_role("button", name="I reviewed the caption").click()
        patient.get_by_role("button", name="Approve and send").click()
        expect(patient.get_by_text("Patient accepted · clinic confirmation pending")).to_be_visible()
        desk.get_by_role("button", name="Confirm this appointment").click()
        expect(patient.get_by_text("Confirmed by clinic")).to_be_visible()

        patient.get_by_role("button", name="End call").click()
        expect(desk.get_by_text("Call ended.")).to_be_visible()
        assert_clean_errors(pe_p + pe_d, ce_p + ce_d, bad_p + bad_d, "sc1 clinic session")
    finally:
        cp.close()
        cd.close()


@register_test(4, "F5+F10", "sc2_phrases_and_decks_bilingual_session")
def t4_sc2_phrases_and_decks_bilingual_session(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        stub_speech_route(page)
        goto_settled(page, f"{ctx.origin}/phrases")
        page.get_by_role("button", name="+ Add phrase").click()
        dlg = page.locator("[role='dialog']")
        dlg.locator("input, textarea").nth(0).fill("मुझे दवाई चाहिए")
        dlg.locator("input, textarea").nth(1).fill("I need medicine")
        page.get_by_role("button", name="Save to library").click()

        page.get_by_label("Search phrases").fill("I need medicine")
        expect(page.get_by_text("मुझे दवाई चाहिए")).to_be_visible()
        page.get_by_role("button", name="Mark favorite").first.click()
        page.get_by_role("button", name="Favorites").click()
        page.get_by_role("button", name="Speak aloud").first.click()
        page.wait_for_timeout(200)
        expect(page.get_by_role("alert")).to_have_count(0)
        page.get_by_role("button", name="Delete").first.click()

        goto_settled(page, f"{ctx.origin}/decks")
        page.get_by_role("button", name="Chest · सीना").click()
        page.get_by_role("button", name="4", exact=True).click()
        page.get_by_role("button", name="Burning · जलन").click()
        sentence = page.locator(".sentence").inner_text()
        assert "सीने" in sentence and "जलन" in sentence and "4/5" in sentence
        page.get_by_role("button", name="Speak to Doctor / Family").click()
        page.wait_for_timeout(200)
        expect(page.get_by_role("alert")).to_have_count(0)
        page.get_by_role("link", name="Open Nightstand SOS").click()
        page.wait_for_timeout(150)
        expect(page.locator('section[aria-label="Nightstand Emergency Mode"]')).to_be_visible()
    finally:
        c.close()


@register_test(4, "F4+F6+F7", "sc3_bedside_sos_emergency_reachability")
def t4_sc3_bedside_sos_emergency_reachability(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=320, height=780)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/sos")
        assert_zero_horizontal_overflow(page, "320px /sos scenario")
        expect(page.locator(".svara-sos-time")).to_be_visible()
        expect(page.get_by_text("Urgent Bedside Phrases")).to_be_visible()
        wcag = audit_wcag_contrast(page)
        assert not wcag["violations"], f"/sos 320px WCAG violations: {wcag['violations'][:5]}"
        page.get_by_role("button", name="RING CAREGIVER CHIME").click()
        expect(page.get_by_role("button", name="STOP CAREGIVER CHIME")).to_be_visible()
        expect(page.get_by_text("LOUD CAREGIVER CHIME ACTIVE")).to_be_visible()
        page.get_by_role("button", name="STOP CAREGIVER CHIME").click()
        expect(page.get_by_role("button", name="RING CAREGIVER CHIME")).to_be_visible()
    finally:
        c.close()


@register_test(4, "F5+F10", "sc4_profile_cadence_lexicon_persistence_reset")
def t4_sc4_profile_cadence_lexicon_persistence_reset(ctx: TestContext) -> None:
    c = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c.new_page()
        goto_settled(page, f"{ctx.origin}/profile")
        page.evaluate(
            """() => {
              localStorage.setItem('svara.personalVoice.v1', 'preserve-voice-id');
              localStorage.setItem('svara.patient.timing', JSON.stringify({version: 1, waitMs: 2700}));
            }"""
        )
        page.reload(wait_until="networkidle")
        expect(page.locator("select").first).to_have_value("2700")
        expect(page.get_by_text(re.compile(r"2\.7\s*s")).first).to_be_visible()

        page.get_by_role("button", name="+ Add term").click()
        page.get_by_label("Term or Name").fill("Dr. Verma")
        page.get_by_role("button", name="Save term").click()
        page.reload(wait_until="networkidle")
        expect(page.get_by_text("Dr. Verma")).to_be_visible()

        page.on("dialog", lambda d: d.accept())
        page.get_by_role("button", name="Reset local data & preferences").click()
        assert page.evaluate("localStorage.getItem('svara.personalVoice.v1')") == "preserve-voice-id"
        expect(page.get_by_text("Dr. Verma")).to_have_count(0)
    finally:
        c.close()


@register_test(4, "F1+F2+F6", "sc5_full_before_after_screenshot_capture")
def t4_sc5_full_before_after_screenshot_capture(ctx: TestContext) -> None:
    ctx.shots_dir.mkdir(parents=True, exist_ok=True)
    captured: list[str] = []

    for vp_name, width, height in (("desktop1440", 1440, 900), ("mobile320", 320, 780)):
        c = new_context(ctx.browser, width=width, height=height)
        try:
            page = c.new_page()
            pe, ce, bad = [], [], []
            page.on("pageerror", lambda e: pe.append(str(e)))
            page.on("console", lambda m: ce.append(m.text) if m.type == "error" else None)
            page.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 500 else None)
            for route in ROUTES:
                goto_settled(page, f"{ctx.origin}{route}")
                assert_zero_horizontal_overflow(page, f"{vp_name} {route}")
                slug = route.strip("/") or "root"
                out = ctx.shots_dir / f"{vp_name}_{slug}.png"
                page.screenshot(path=str(out), full_page=False)
                assert out.is_file() and out.stat().st_size > 1000, f"Empty screenshot {out}"
                captured.append(out.name)
            assert_clean_errors(pe, ce, bad, vp_name)
        finally:
            c.close()

    # Private Review state capture
    c_pr = new_context(ctx.browser, width=1280, height=800)
    try:
        page = c_pr.new_page()
        goto_settled(page, f"{ctx.origin}/patient")
        page.get_by_role("button", name="Try a sample call").click()
        page.get_by_role("button", name="Use example transcript (no recognition)").click()
        expect(page.get_by_role("heading", name="Private review")).to_be_visible()
        out_pr = ctx.shots_dir / "desktop1280_private_review.png"
        page.screenshot(path=str(out_pr), full_page=False)
        assert out_pr.is_file() and out_pr.stat().st_size > 1000
        captured.append(out_pr.name)
    finally:
        c_pr.close()

    # Style Guide light & dark capture (requires web/style-guide.html)
    uri = style_guide_uri(ctx.repo_root)
    c_sg = new_context(ctx.browser, width=1280, height=800, mic=False)
    try:
        page = c_sg.new_page()
        goto_settled(page, uri)
        out_sg_l = ctx.shots_dir / "style_guide_light.png"
        page.screenshot(path=str(out_sg_l), full_page=False)
        activate_dark_mode(page)
        out_sg_d = ctx.shots_dir / "style_guide_dark.png"
        page.screenshot(path=str(out_sg_d), full_page=False)
        assert out_sg_l.stat().st_size > 1000 and out_sg_d.stat().st_size > 1000
        captured.extend([out_sg_l.name, out_sg_d.name])
    finally:
        c_sg.close()

    assert len(captured) >= 19
