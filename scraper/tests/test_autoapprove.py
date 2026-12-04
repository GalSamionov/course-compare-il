"""אישור אוטומטי של קורס חדש (autoapprove.py): מה עולה לבד, ומה נשאר לגל."""

from datetime import date

from lamadti_scraper.autoapprove import hold_reasons

TODAY = date(2026, 12, 3)


def item(title="קורס פיתוח אתרים", title_confidence="high", **fields):
    summary = {"title": {"value": title, "quote": title, "confidence": title_confidence, "issues": []}}
    if not fields:
        fields = {"site_price_ils": {"value": 9000}}
    for name, value in fields.items():
        summary[name] = {"quote": "", "confidence": "high", "issues": [], **value}
    return {"kind": "new_course", "new": summary, "reasons": ["new_course"]}


def test_a_clear_course_with_facts_goes_up_by_itself():
    assert hold_reasons(item(), "קורס פיתוח אתרים", TODAY) == []


def test_a_workshop_or_lecture_goes_up_too():
    assert hold_reasons(item(), "סדנת בינה מלאכותית לעסקים", TODAY) == []
    assert hold_reasons(item(), "הרצאה: אוטומציות עם n8n", TODAY) == []


def test_a_course_about_events_is_still_a_course():
    assert hold_reasons(item(), "קורס ניהול אירועים", TODAY) == []
    assert hold_reasons(item(), "הפקת אירועים", TODAY) == []


def test_an_event_or_trip_stays_for_gal():
    assert "maybe_not_learning" in hold_reasons(item(), "כנס הבינה המלאכותית 2027", TODAY)
    assert "maybe_not_learning" in hold_reasons(item(), "טיול לימודי לגליל", TODAY)
    assert "maybe_not_learning" in hold_reasons(item(), "אירוע השקה", TODAY)


def test_an_old_year_in_the_name_stays_for_gal():
    assert "old_year_in_title" in hold_reasons(item(), "קיץ 2023 כמותי 1", TODAY)
    assert hold_reasons(item(), "מחזור ינואר 2027", TODAY) == []


def test_an_unclear_name_stays_for_gal():
    assert "title_unclear" in hold_reasons(item(title_confidence="medium"), "קורס", TODAY)


def test_a_page_with_only_a_name_stays_for_gal():
    assert "no_facts" in hold_reasons(item(admission={"value": "ראיון"}), "קורס", TODAY)


def test_a_start_date_in_the_past_stays_for_gal():
    reasons = hold_reasons(item(next_cohort_date={"value": "2026-01-01", "issues": ["cohort_in_past"]}), "קורס", TODAY)
    assert "next_cohort_date:cohort_in_past" in reasons


def test_a_price_out_of_range_stays_for_gal():
    reasons = hold_reasons(item(site_price_ils={"value": 5, "issues": ["price_out_of_range"]}), "קורס", TODAY)
    assert "site_price_ils:price_out_of_range" in reasons


def test_a_change_to_an_existing_course_is_never_automatic():
    assert hold_reasons({"kind": "field", "field": "site_price_ils"}, "קורס", TODAY) == ["not_new_course"]
