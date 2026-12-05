import json
import os
import re
from datetime import date, timedelta
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, ProxyHandler, Request, build_opener

from sqlalchemy import text

from tests.conftest import databases, system
from tests.support import future
from tests.test_load import serve


class OriginalResponse(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Client:
    def __init__(self, port):
        self.base = f"http://127.0.0.1:{port}"
        self.http = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()), OriginalResponse())
        self.token = None

    def request(self, method, route, data=None):
        request = Request(self.base + route, data=None if data is None else urlencode(data).encode(), method=method)
        try:
            response = self.http.open(request, timeout=15)
        except HTTPError as error:
            response = error
        with response:
            return response.code, response.read().decode("utf-8"), response.headers.get("Location", "")

    def get(self, route):
        return self.request("GET", route)

    def post(self, route, **fields):
        return self.request("POST", route, {"csrf_token": self.token, **fields})

    def login_page(self):
        result = self.get("/login")
        self.set_token(result)
        return result

    def sign_in(self, name, secret):
        self.login_page()
        result = self.post("/login", username=name, password=secret)
        self.set_token(self.get("/devices"))
        return result

    def set_token(self, response):
        match = re.search(r'name="csrf_token" value="([^"]+)"', response[1])
        self.token = match[1] if match else None


def test_c_acceptance(system):
    lab = system
    outcomes = {}
    area = Path(os.environ["LABBOOKING_EVIDENCE_DIR"])
    output = area / "c-independent-http.json"

    def record(key, passed, **details):
        outcomes[key] = {"passed": bool(passed), **details}
        output.write_text(json.dumps(outcomes, ensure_ascii=False, indent=2), encoding="utf-8")

    def by_id(path):
        if not re.fullmatch(r"/bookings/\d+", path):
            return {}
        rows = lab.rows("SELECT * FROM bookings WHERE id=:id", id=int(path.split("/")[-1]))
        return dict(rows[0]) if rows else {}

    def active(device, slot):
        return lab.rows(
            "SELECT id FROM bookings WHERE device_id=:device AND booking_date=:day "
            "AND slot=:slot AND status='Confirmed'", device=device, day=day, slot=slot,
        )

    def privacy(body, names=False):
        return all(value not in body for value in lab.phones.values()) and (
            not names or all(name not in body for name in ("reader", "other", "manager"))
        )

    def snapshot():
        return tuple(lab.rows(f"SELECT * FROM {table} ORDER BY id") for table in ("devices", "bookings"))

    with serve(lab.app) as port:
        owner, other, admin, anon = (Client(port) for _ in range(4))
        anonymous_login = anon.login_page()
        login = owner.sign_in("reader", lab.passwords["reader"])
        other_login = other.sign_in("other", lab.passwords["other"])
        adm_login = admin.sign_in("manager", lab.passwords["manager"])
        record("SM02-01", all(r[0] == 303 and r[2] == "/devices" for r in (login, other_login, adm_login)),
               login_status=[login[0], other_login[0], adm_login[0]])
        device_paths = {}
        for code in ("C-SCOPE-A", "C-SCOPE-B"):
            added = admin.post("/admin/devices", code=code, name=code, location="C-lab", status="Available")
            row = lab.rows("SELECT id FROM devices WHERE code=:code", code=code)
            assert added[0] == 303 and len(row) == 1, (code, added[0], len(row))
            device_paths[code] = row[0]["id"]
        device, alternate = device_paths.values()
        directory = owner.get("/devices")
        record("SM02-02", directory[0] == 200 and "C-SCOPE-A" in directory[1]
               and lab.phones["reader"] in directory[1] and lab.phones["other"] not in directory[1]
               and lab.phones["manager"] not in directory[1], http=directory[0])
        day = future(4)
        owner_id = lab.rows("SELECT id FROM users WHERE username='reader'")[0]["id"]
        availability_path = f"/devices/{device}/availability?date={day}"
        availability = owner.get(availability_path)
        record("SM02-03", availability[0] == 200 and availability[1].count("可预约") == 2
               and all(value in availability[1] for value in ("08:00", "12:00", "13:30", "17:30"))
               and privacy(availability[1]), http=availability[0])

        form = dict(device_id=device, booking_date=day, slot="AM")

        def confirm(key, response, target, slot):
            row = by_id(response[2])
            good = response[0] == 303 and row.get("status") == "Confirmed" and row.get("user_id") == owner_id
            good = good and row.get("device_id") == target and str(row.get("booking_date")) == day
            good = good and row.get("slot") == slot and len(active(target, slot)) == 1
            record(key, good, http=response[0], final_status=row.get("status"), slot=slot)
            return good

        original = owner.post("/bookings", **form)
        detail = original[2]
        created = confirm("SM03-AM", original, device, "AM")
        record("SM02-04", created, http=original[0])
        assert detail, "creation did not provide a detail Location"
        old_id = int(detail.split("/")[-1])
        start_snapshot = by_id(detail)
        mine = owner.get("/bookings")
        detail_page = owner.get(detail)
        record("SM02-05", mine[0] == detail_page[0] == 200 and f'href="{detail}"' in mine[1]
               and "已确认" in detail_page[1] and day in detail_page[1] and privacy(detail_page[1]),
               http=[mine[0], detail_page[0]])

        for actor, sm_key, suffix in ((owner, "SM02-08", "repeat"), (other, "SM02-09", "occupied")):
            rejected = actor.post("/bookings", **form)
            found = re.search(r'<p role="alert">(.*?)</p>', rejected[1], re.DOTALL)
            private = privacy(rejected[1], names=True)
            alert = found[1].strip() if found and private else "[not retained]"
            confirmed = len(active(device, "AM"))
            correct_conflict = (rejected[0] == 409 and "时段已被预约" in alert
                                and day in alert and "AM" in alert and private and confirmed == 1)
            business_code_visible = "C-SCOPE-A" in alert
            good = correct_conflict and business_code_visible
            observed = dict(http=rejected[0], confirmed=confirmed, alert=alert, business_code="C-SCOPE-A",
                            business_code_visible=business_code_visible, normal_conflict=correct_conflict,
                            internal_device_id_visible=f"#{device}" in alert, privacy_preserved=private)
            record(sm_key, good, **observed)
            record("SM03-" + suffix, correct_conflict, **observed)

        mixed = owner.get(availability_path)
        pm = owner.post("/bookings", **{**form, "slot": "PM"})
        confirm("SM03-PM", pm, device, "PM")
        cross = owner.post("/bookings", **{**form, "device_id": alternate})
        confirm("SM03-cross-device", cross, alternate, "AM")
        record("E2E03-availability", mixed[0] == 200 and "已占用" in mixed[1] and "可预约" in mixed[1])

        before = snapshot()
        guessed = other.get(detail)
        other_mine = other.get("/bookings")
        denied_cancel = other.post(detail + "/cancel")
        record("SM02-10", guessed[0] == denied_cancel[0] == 404 and other_mine[0] == 200
               and f'href="{detail}"' not in other_mine[1] and privacy(guessed[1]) and privacy(denied_cancel[1])
               and before == snapshot(), http=[guessed[0], denied_cancel[0]])
        denied_admin_area = owner.get("/admin/bookings")
        admin_area = admin.get("/admin/bookings")
        record("SM02-11", denied_admin_area[0] == 403 and admin_area[0] == 200 and privacy(admin_area[1]),
               http=[denied_admin_area[0], admin_area[0]])
        admin_book = admin.post("/bookings", **form)
        admin_cancel = admin.post(detail + "/cancel")
        record("SM02-12", admin_book[0] == admin_cancel[0] == 403 and original[0] == 303
               and privacy(admin_book[1]) and privacy(admin_cancel[1]) and before == snapshot(),
               http=[admin_book[0], admin_cancel[0]])

        cancellation = owner.post(detail + "/cancel")
        archived = by_id(detail)
        archived_page = owner.get(detail)
        record("SM02-06", cancellation[0] == 303 and archived == dict(start_snapshot, status="Cancelled")
               and archived_page[0] == 200 and "已取消" in archived_page[1] and not active(device, "AM"),
               http=[cancellation[0], archived_page[0]], final_status=archived.get("status"))
        rebook = owner.post("/bookings", **form)
        rebook_ok = confirm("SM03-rebook", rebook, device, "AM")
        history = owner.get("/bookings")
        record("SM02-07", rebook_ok and rebook[2] != detail and by_id(detail) == archived
               and f'href="{detail}"' in history[1] and f'href="{rebook[2]}"' in history[1],
               http=rebook[0])

        past = date.fromisoformat(future(-2))
        with lab.maintenance.begin() as conn:
            past_id = conn.scalar(text("""
                INSERT INTO bookings(user_id,device_id,booking_date,slot,status,start_at,end_at)
                VALUES (:owner,:device,:past,'AM','Confirmed',
                        (:past+TIME '08:00') AT TIME ZONE 'Asia/Shanghai',
                        (:past+TIME '12:00') AT TIME ZONE 'Asia/Shanghai') RETURNING id
                """), dict(owner=owner_id, device=device, past=past))
        device_admin = f"/admin/devices/{device}"
        affected_path = device_admin + "/affected-bookings"
        coordination = "/admin" + rebook[2] + "/coordination"
        history_before = snapshot()[1]
        disabled = admin.post(device_admin + "/disable")
        after_disable = owner.get("/devices")
        denied_booking = owner.post("/bookings", **{**form, "booking_date": future(8)})
        affected = admin.get(affected_path)
        ids = {int(i) for i in re.findall(r'href="/admin/bookings/(\d+)/coordination"', affected[1])}
        should_appear = {int(r[2].split("/")[-1]) for r in (rebook, pm) if r[2]}
        coord = admin.get(coordination)
        ordinary_coord = owner.get(coordination)
        anonymous_coord = anon.get(coordination)
        record("E2E04", disabled[0] == 303 and after_disable[0] == 200
               and re.search(r"C-SCOPE-A.*?Disabled", after_disable[1], re.DOTALL)
               and denied_booking[0] == 409 and affected[0] == 200 and ids == should_appear
               and old_id not in ids and past_id not in ids and privacy(affected[1])
               and coord[0] == 200 and lab.phones["reader"] in coord[1]
               and lab.phones["other"] not in coord[1] and lab.phones["manager"] not in coord[1]
               and ordinary_coord[0] == 403 and anonymous_coord[0] == 302 and snapshot()[1] == history_before,
               http=[disabled[0], after_disable[0], denied_booking[0], affected[0], coord[0],
                     ordinary_coord[0], anonymous_coord[0]], affected_ids=sorted(ids), expected_ids=sorted(should_appear))
        enabled = admin.post(device_admin + "/enable")
        reenabled = owner.post("/bookings", **{**form, "booking_date": future(8)})
        record("E2E04-reenable", enabled[0] == reenabled[0] == 303
               and by_id(reenabled[2]).get("status") == "Confirmed", http=[enabled[0], reenabled[0]])
        record("E2E06-public-and-logout", anonymous_login[0] == 200 and owner.post("/logout")[0] == 303
               and owner.get("/devices")[0] == 302, anonymous_login=anonymous_login[0])
    failed = [key for key, result in outcomes.items() if not result["passed"]]
    assert not failed, failed
