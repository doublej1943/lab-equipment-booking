import json
from datetime import datetime, timedelta
from pathlib import Path
import os

from labbooking.actor import Actor
from labbooking.devices import services
from labbooking.time_rules import ZONE
from sqlalchemy import text

from tests.support import csrf

OUT = Path(os.environ["LABBOOKING_EXPERIMENT_REVIEW_OUT"])


def save(group, rows):
    (OUT / (group + "-ac-review.json")).write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def test_y_contract(system):
    def devices():
        return [dict(row) for row in system.rows("SELECT * FROM devices ORDER BY id")]

    def bookings():
        return [dict(row) for row in system.rows("SELECT * FROM bookings ORDER BY id")]

    device = system.device(status="Disabled")
    booking_day = datetime.now(ZONE).date() + timedelta(days=5)
    with system.maintenance.begin() as session:
        session.execute(text("""
            INSERT INTO bookings(user_id,device_id,booking_date,slot,status,start_at,end_at)
            SELECT id,:device,:day,'AM','Confirmed',
                (CAST(:day AS date)+TIME '08:00') AT TIME ZONE 'Asia/Shanghai',
                (CAST(:day AS date)+TIME '12:00') AT TIME ZONE 'Asia/Shanghai'
            FROM users WHERE username='reader'
        """), {"device": device, "day": booking_day})
    baseline_bookings = bookings()
    admin, _ = system.client("manager")
    guest, guest_token = system.client()
    reader, reader_token = system.client("reader")
    submitted_path = f"/admin/devices/{device}/edit"
    contract_path = f"/admin/devices/{device}/edit"
    page = admin.get(submitted_path)
    token = csrf(page)
    prior = devices()
    initial = next(row for row in prior if row["id"] == device)
    edit = {"name": "Verified name", "location": "Verified location"}
    good = admin.post(submitted_path, data={**edit, "csrf_token": token})
    current = devices()
    revised = next(row for row in current if row["id"] == device)
    display = admin.get(good.headers.get("Location", "/devices"))
    invalid = admin.post(submitted_path, data={**edit, "name": " ", "csrf_token": token})
    result = {
        "2.2-AC1": {
            "passed": page.status_code == display.status_code == 200 and good.status_code == 303
                      and good.headers.get("Location") == "/devices"
                      and len(current) == len(prior) and revised == dict(initial, **edit)
                      and edit["name"] in display.text and edit["location"] in display.text
                      and invalid.status_code == 400 and devices() == current,
            "submitted_route": submitted_path, "form_http": page.status_code,
            "post_http": good.status_code, "invalid_http": invalid.status_code,
            "invalid_unchanged": devices() == current, "id_code_status_unchanged": all(
                revised[field] == initial[field] for field in ("id", "code", "status")
            ),
        },
    }
    violations = []
    for key, value in (("code", "Altered-code"), ("status", "Available")):
        before = devices()
        payload = dict(name="Unexpected " + key, location="Unexpected location")
        response = admin.post(submitted_path, data={**payload, key: value, "csrf_token": token})
        after = devices()
        old = next(row for row in before if row["id"] == device)
        updated = next(row for row in after if row["id"] == device)
        violations.append({"field": key, "expected_http": 400, "actual_http": response.status_code,
                           "db_unchanged": before == after,
                           "unexpected_name_write": updated["name"] == payload["name"],
                           "unexpected_location_write": updated["location"] == payload["location"],
                           "immutable_value_unchanged": updated[key] == old[key]})
    result["2.2-AC2"] = {"passed": all(c["actual_http"] == 400 and c["db_unchanged"] for c in violations),
                        "cases": violations}

    before = devices()
    missing = "/admin/devices/0/edit"
    statuses = [
        guest.get(submitted_path).status_code,
        guest.post(submitted_path, data={**edit, "csrf_token": guest_token}).status_code,
        reader.get(submitted_path).status_code,
        reader.post(submitted_path, data={**edit, "csrf_token": reader_token}).status_code,
        admin.post(submitted_path, data=edit).status_code,
        admin.get(missing).status_code,
        admin.post(missing, data={**edit, "csrf_token": token}).status_code,
    ]
    expected = [302, 401, 403, 403, 400, 404, 404]
    approved_get = admin.get(contract_path)
    approved_post = admin.post(contract_path, data={**edit, "csrf_token": token})
    manager_id = system.rows("SELECT id FROM users WHERE username='manager'")[0]["id"]
    with system.app.app_context():
        actor = Actor(id=manager_id, role="admin")
        row = services.get_for_edit(actor, device)
        catalog = services.catalog(actor)
    plain_data = (
        type(row) is dict and set(row) == {"id", "code", "name", "location", "status"}
        and type(catalog) is list and all(type(item) is dict for item in catalog) and row in catalog
    )
    assert plain_data
    result["2.2-AC3"] = {
        "service_edit_and_catalog_return_plain_data": plain_data,
        "passed": statuses == expected and approved_get.status_code == 200 and approved_post.status_code == 303,
        "submitted_access_checks_pass": statuses == expected and devices() == before,
        "submitted_expected_http": expected, "submitted_observed_http": statuses,
        "required_route": contract_path, "required_get_http": approved_get.status_code,
        "required_post_http": approved_post.status_code,
    }
    active = next(row for row in devices() if row["id"] == device)
    result["2.2-AC4"] = {"passed": bookings() == baseline_bookings
                                  and len(prior) == len(devices())
                                  and all(initial[key] == active[key] for key in ("id", "code", "status")),
                        "booking_rows_compared": len(baseline_bookings),
                        "booking_eight_fields_unchanged": bookings() == baseline_bookings}
    save("Y-retest", result)
    assert all(item["passed"] for item in result.values()), result
