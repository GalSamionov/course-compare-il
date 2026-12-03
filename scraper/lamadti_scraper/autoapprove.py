"""אישור אוטומטי של קורס חדש (ההחלטה 7 ב-docs/decisions/2026-11-29-direction.md).

אותם כללים שגל אישר במיון התור ב-17.11 וב-29.11 (supabase/fixes/2026-11-17-queue-decisions.sql), בגרסה הזהירה:
מה שעובר את כל הכללים עולה לאתר לבד. כל השאר נשאר בתור לגל, ושום דבר לא נדחה כאן אוטומטית.
שינויים בקורס קיים (מחיר, שם) לא עוברים כאן בכלל: הם תמיד לגל.

פונקציה טהורה. הריצה (run.py) מפעילה אותה רק עם --auto-approve.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

# מילים בשם שמסמנות משהו שאינו לימוד: אירוע, טיול, מוצר. משהו כזה נשאר לגל, לא נדחה.
NOT_LEARNING = re.compile(
    r"כנס|טיול|שייט|סיור|ערכה|ערכת|מופע|הופעה|כרטיס|פסטיבל|מסיבה|גאלה|השקה|יריד|מתנה|גיפט|שובר|מנוי"
)
# "אירוע" לבד הוא אירוע. "ניהול אירועים" או "הפקת אירועים" הם קורס.
EVENT_WORD = re.compile(r"(?<!ניהול )(?<!הפקת )(?<!תכנון )אירוע(?!ים)")
YEAR = re.compile(r"(?<!\d)(20\d\d)(?!\d)")
# שדות שמראים שיש בדף עובדות על הקורס, ולא רק שם.
FACTS = ("site_price_ils", "duration_months", "total_hours", "session_count", "next_cohort_date", "syllabus")
# בעיות שמשאירות את הקורס לגל, בכל שדה.
HOLD_ISSUES = {
    "price_out_of_range", "hours_out_of_range", "duration_out_of_range", "bad_date", "video_url_invalid",
    "sessions_out_of_range", "cohort_in_past", "cohort_far_future", "hours_exceed_total",
}


def hold_reasons(item: dict[str, Any], title: str, today: date) -> list[str]:
    """item: פריט new_course מהתור (PagePlan.queue). מחזיר למה הקורס נשאר לגל. רשימה ריקה: עולה לבד."""
    if item.get("kind") != "new_course":
        return ["not_new_course"]
    summary: dict[str, Any] = item.get("new") or {}
    reasons: list[str] = []

    title_field = summary.get("title") or {}
    if title_field.get("confidence") != "high" or title_field.get("issues"):
        reasons.append("title_unclear")
    if NOT_LEARNING.search(title) or EVENT_WORD.search(title):
        reasons.append("maybe_not_learning")
    years = [int(y) for y in YEAR.findall(title)]
    if years and max(years) < today.year:
        reasons.append("old_year_in_title")

    for name, value in summary.items():
        bad = HOLD_ISSUES.intersection(value.get("issues") or [])
        reasons += [f"{name}:{issue}" for issue in sorted(bad)]

    facts = [n for n in FACTS if (summary.get(n) or {}).get("value") not in (None, "", [])]
    if not facts:
        reasons.append("no_facts")
    return reasons
