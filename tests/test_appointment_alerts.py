import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from appointment_alerts import Appointment, notification_for


def test_confirmed_appointment_contains_no_clinical_detail():
    appointment = Appointment("APT-2048", "Mina", "+15550101010", "2026-11-03 09:30", "confirmed")

    assert notification_for(appointment) == "Appointment APT-2048 confirmed for 2026-11-03 09:30."


def test_pending_appointment_is_silent():
    appointment = Appointment("APT-2048", "Mina", "+15550101010", "2026-11-03 09:30", "pending")

    assert notification_for(appointment) is None
