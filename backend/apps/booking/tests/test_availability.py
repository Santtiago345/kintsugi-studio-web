import datetime

import pytest

from apps.catalog.models import Professional, Schedule, ScheduleException

from ..models import Appointment
from ..services import available_slots

MONDAY = datetime.date(2026, 11, 30)


@pytest.fixture
def professional(db):
    return Professional.objects.create(name="Marce")


def _add_schedule(professional, weekday=0, start="08:00", end="10:00"):
    Schedule.objects.create(
        professional=professional,
        weekday=weekday,
        start_time=start,
        end_time=end,
    )


@pytest.mark.django_db
def test_slots_are_aligned_to_step_and_bounded(professional):
    _add_schedule(professional)

    slots = available_slots(professional, MONDAY, 30)

    assert slots[0] == {"start": "08:00", "end": "08:30"}
    assert slots[-1] == {"start": "09:30", "end": "10:00"}
    assert len(slots) == 7


@pytest.mark.django_db
def test_no_schedule_yields_no_slots(professional):
    _add_schedule(professional, weekday=1)  # Tuesday, but date is Monday

    assert available_slots(professional, MONDAY, 30) == []


@pytest.mark.django_db
def test_rest_exception_removes_all_slots(professional):
    _add_schedule(professional)
    ScheduleException.objects.create(
        professional=professional,
        date=MONDAY,
        reason=ScheduleException.Reason.REST,
    )

    assert available_slots(professional, MONDAY, 30) == []


@pytest.mark.django_db
def test_reduced_exception_shrinks_the_window(professional):
    _add_schedule(professional)
    ScheduleException.objects.create(
        professional=professional,
        date=MONDAY,
        reason=ScheduleException.Reason.REDUCED,
        start_time="08:30",
        end_time="10:00",
    )

    slots = available_slots(professional, MONDAY, 30)
    starts = [slot["start"] for slot in slots]

    assert "08:00" not in starts
    assert "08:15" not in starts
    assert starts[0] == "08:30"


@pytest.mark.django_db
def test_busy_intervals_block_overlapping_slots(professional):
    _add_schedule(professional)
    Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date=MONDAY,
        start_time="08:30",
        end_time="09:00",
    )

    slots = available_slots(professional, MONDAY, 30)
    starts = [slot["start"] for slot in slots]

    assert "08:15" not in starts  # 08:15–08:45 overlaps
    assert "08:30" not in starts
    assert "08:45" not in starts
    assert "08:00" in starts
    assert "09:00" in starts
