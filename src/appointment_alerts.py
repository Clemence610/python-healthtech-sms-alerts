"""Patient-safe appointment notifications sent through Infrai SMS."""

from dataclasses import dataclass
import os
import time
from typing import Any
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json


class InfraiError(RuntimeError):
    """A business response returned by the API."""

    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


@dataclass(frozen=True)
class Appointment:
    appointment_id: str
    patient_first_name: str
    phone_number: str
    start_time: str
    status: str


def notification_for(appointment: Appointment) -> str | None:
    """Return only the minimum operational detail appropriate for a status."""
    if appointment.status == "confirmed":
        return f"Appointment {appointment.appointment_id} confirmed for {appointment.start_time}."
    if appointment.status == "cancelled":
        return f"Appointment {appointment.appointment_id} was cancelled. Please contact the clinic."
    return None


class InfraiSms:
    def __init__(self, api_key: str, opener=urlopen):
        self.api_key = api_key
        self.opener = opener

    def send(self, appointment: Appointment) -> dict[str, Any]:
        message = notification_for(appointment)
        if message is None:
            return {"sent": False, "reason": "status has no patient notification"}
        # The domain decision above feeds the documented sms.batch.send capability.
        payload = {"messages": [{"to": appointment.phone_number, "message": message}]}
        request = Request(
            "https://api.infrai.cc/v1/sms/batch/send",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(3):
            try:
                response = self.opener(request)
                status = response.status
                envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                raise RuntimeError("Infrai transport request failed") from error

            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                if status == 429 and attempt < 2:
                    retry_after = detail.get("retry_after", 2)
                    time.sleep(float(retry_after) * (2**attempt))
                    continue
                raise InfraiError(detail.get("code", "request_rejected"), detail, status)
            return {"sent": True, "data": envelope.get("data"), "metadata": envelope.get("metadata")}
        raise RuntimeError("notification retry budget exhausted")


def service_from_environment() -> InfraiSms:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    return InfraiSms(key)
