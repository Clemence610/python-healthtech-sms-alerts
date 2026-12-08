import os

from appointment_alerts import Appointment, notification_for, service_from_environment


appointment = Appointment(
    appointment_id="APT-2048",
    patient_first_name="Mina",
    phone_number=os.environ.get("APPOINTMENT_PHONE_NUMBER", "+15550101010"),
    start_time="2026-11-03 09:30",
    status="confirmed",
)

print(notification_for(appointment))
if __name__ == "__main__" and os.environ.get("INFRAI_API_KEY"):
    print(service_from_environment().send(appointment))
