from datetime import datetime, timedelta

from dateutil import rrule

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
