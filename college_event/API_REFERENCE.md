# Eventify API Reference

Base URL while developing: `http://127.0.0.1:8000`

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/events/` | Public | List all events with registration counts. |
| GET | `/api/events/categories/` | Public | List event categories and event counts. |
| GET | `/api/events/<event_id>/` | Public | Get one event. |
| POST | `/api/events/<event_id>/register/` | Student | Register the logged-in student for an event. |
| GET | `/api/my-registrations/` | Student | Get the logged-in student's registrations. |
| GET | `/api/coordinator/events/` | Coordinator | Get events created by the logged-in coordinator. |
| GET | `/api/coordinator/reports/` | Coordinator | Get event and participant totals for the logged-in coordinator. |

## Example

Open this URL in a browser to receive JSON:

```text
http://127.0.0.1:8000/api/events/
```

Protected endpoints use the same Django login session as the website. A student or coordinator must log in through the normal Eventify login page before opening their protected API endpoint.
