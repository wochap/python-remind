from datetime import datetime, timedelta

from dateutil import rrule
from vobject.base import readOne

from remind import Remind


def test_all_weekdays_does_not_emit_empty_omit() -> None:
    weekdays = tuple(range(7))
    recurrence = rrule.rruleset()
    recurrence.rrule(
        rrule.rrule(
            rrule.WEEKLY,
            dtstart=datetime(2020, 6, 8),
            count=7,
            byweekday=weekdays,
        )
    )

    result = Remind._parse_rruleset(recurrence, timedelta(hours=1))

    assert result == ["*1", "UNTIL Jun 14 2020"]


def test_ics_exdates_are_scoped_to_recurring_event() -> None:
    calendar = readOne(
        """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:daily-sync
DTSTART:20260812T150000Z
DTEND:20260812T153000Z
RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH
EXDATE:20260813T150000Z
EXDATE:20260820T150000Z
SUMMARY:Daily sync
END:VEVENT
END:VCALENDAR
"""
    )

    result = Remind(localtz="UTC").to_reminders(calendar)

    assert result == (
        "PUSH-OMIT-CONTEXT\n"
        "OMIT 2026-08-13\n"
        "OMIT 2026-08-20\n"
        "REM Aug 12 2026 *1 SKIP OMIT Fri Sat Sun AT 15:00 DURATION 0:30 TZ UTC MSG Daily sync\n"
        "POP-OMIT-CONTEXT\n"
    )


def test_recurrence_override_excludes_master_occurrence() -> None:
    calendar = readOne(
        """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:daily-sync
DTSTART:20260831T130000Z
DTEND:20260831T133000Z
RRULE:FREQ=DAILY;COUNT=2
SUMMARY:Daily sync
END:VEVENT
BEGIN:VEVENT
UID:daily-sync
RECURRENCE-ID:20260831T130000Z
DTSTART:20260831T133000Z
DTEND:20260831T140000Z
SUMMARY:Daily sync moved
END:VEVENT
END:VCALENDAR
"""
    )

    result = Remind(localtz="UTC").to_reminders(calendar)

    assert result == (
        "PUSH-OMIT-CONTEXT\n"
        "OMIT 2026-08-31\n"
        "REM Aug 31 2026 *1 UNTIL Sep 1 2026 AT 13:00 DURATION 0:30 TZ UTC MSG Daily sync\n"
        "POP-OMIT-CONTEXT\n"
        "REM Aug 31 2026 AT 13:30 DURATION 0:30 TZ UTC MSG Daily sync moved\n"
    )
