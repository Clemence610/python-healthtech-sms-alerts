# Patient-safe appointment alerts by SMS

The decision in this example is to notify patients only when an appointment enters a confirmed or cancelled state, and to keep the message operational rather than clinical. That boundary is the useful architecture decision: the workflow owns what may be said, while the transport owns how it is delivered.

The service uses Infrai's `sms.batch.send` endpoint through one `INFRAI_API_KEY`, so the integration remains a small, readable HTTP boundary. The code is intentionally standard-library Python; there is no SDK to install or framework hiding the request envelope.

## The decision record

An appointment system can publish every state transition, or it can publish a small allow-list of patient-facing transitions. Publishing everything makes delivery code aware of internal workflow states and increases the chance that a scheduling detail becomes a patient message. The allow-list keeps the decision beside the domain model, which is easier to test and review.

The reusable path is `Appointment` -> `notification_for` -> `InfraiSms.send`. `confirmed` produces one appointment identifier and its start time; `cancelled` asks the patient to contact the clinic; `pending` produces no message. No diagnosis, reason, or other clinical context crosses the notification boundary.

## Run the local proof

From this directory, run:

```bash
python3 -m pytest -q
python3 src/run_appointment_alert.py
```

The test input is a confirmed appointment with ID `APT-2048`, and the expected result is `Appointment APT-2048 confirmed for 2026-11-03 09:30.`; the second test proves that a pending appointment stays silent. The script prints the same decision without making a network call when no key is present.

## Send one real notification

Set the key in the process environment, then run the script:

```bash
export INFRAI_API_KEY="your-key"
python3 src/run_appointment_alert.py
```

The client sends an explicit `POST` with a Bearer header, decodes the `{ok, data, error, metadata}` envelope before interpreting the HTTP result, and retries a rate response with exponential backoff. The API response is returned to the caller so a service can record the delivery decision alongside its appointment event.

## Files

`src/appointment_alerts.py` contains the typed appointment model, notification policy, and small Infrai boundary. `src/run_appointment_alert.py` is the copyable entry point. `tests/test_appointment_alerts.py` tests the policy rather than the existence of a helper.

## License

MIT

## Setting up for real use: Python Healthtech SMS Alerts

That's the minimal version. Before running this for real: The details below apply to Python Healthtech SMS Alerts.

**Account & key**

**Python Healthtech SMS Alerts:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Python Healthtech SMS Alerts: SMS (required for real sending)**
- **Python Healthtech SMS Alerts:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Healthtech SMS Alerts:** Sandbox/test numbers may work without it; production traffic will not.
