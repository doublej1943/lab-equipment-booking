"""B's reproducible NFR-01/02 run on disposable PostgreSQL, through Waitress."""
import http.client
import json
import math
import os
import platform
import re
import time
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import contextmanager
from datetime import date, timedelta
from http.cookies import SimpleCookie
from pathlib import Path
from secrets import token_urlsafe
from threading import Barrier, Lock, Thread
from urllib.parse import urlencode

import pytest
from sqlalchemy import text
from waitress import create_server
from labbooking.auth.services import preset_rows
from labbooking.auth.models import User
from .support import future


class Browser:
    def __init__(self, port, name, password):
        self.port = port
        self.cookie = ""
        self.name = name
        status, page = self.request("GET", "/login")
        assert status == 200
        status, _ = self.request("POST", "/login", dict(username=name, password=password,
                                                       csrf_token=self.token_from(page)))
        assert status == 303
        status, page = self.request("GET", "/devices")
        assert status == 200
        self.token = self.token_from(page)

    @staticmethod
    def token_from(page):
        return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)

    def request(self, method, path, form=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        headers = {"Cookie": self.cookie}
        if form is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        try:
            connection.request(method, path, urlencode(form) if form is not None else None, headers)
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            if response.getheader("Set-Cookie"):
                cookies = SimpleCookie(response.getheader("Set-Cookie"))
                if "session" in cookies:
                    self.cookie = "session=" + cookies["session"].value
            return response.status, body
        finally:
            connection.close()


@contextmanager
def serve(app):
    server = create_server(app, host="127.0.0.1", port=0, threads=24, asyncore_loop_timeout=1)
    worker = Thread(target=server.run, daemon=True)
    worker.start()
    try:
        yield int(server.effective_port)
    finally:
        server.task_dispatcher.shutdown()
        server.close()
        worker.join(5)


def seed(lab):
    password = token_urlsafe(32)
    accounts = [dict(username=f"load-{i:02}", password=password, phone=f"138{i:08}", role="user")
                for i in range(20)]
    with lab.maintenance.begin() as conn:
        conn.execute(User.__table__.insert(), preset_rows(accounts))
        conn.execute(text("""
            INSERT INTO devices(code,name,location,status)
            SELECT 'EQ-'||lpad(i::text,3,'0'), '仪器-'||i, '房间-'||i,
                   CASE WHEN i%5=0 THEN 'Disabled' ELSE 'Available' END
            FROM generate_series(1,100) AS i
        """))
        conn.execute(text("""
            INSERT INTO bookings(user_id,device_id,booking_date,slot,status,start_at,end_at)
            SELECT (SELECT id FROM users WHERE username='reader'), d.id, DATE '2020-01-01'+i,
                   'AM','Confirmed', (DATE '2020-01-01'+i+TIME '08:00') AT TIME ZONE 'Asia/Shanghai',
                   (DATE '2020-01-01'+i+TIME '12:00') AT TIME ZONE 'Asia/Shanghai'
            FROM devices d CROSS JOIN generate_series(1,10) AS i
        """))
    return accounts, password


def evidence(name, data):
    directory = os.environ.get("LABBOOKING_EVIDENCE_DIR")
    if directory:
        folder = Path(directory)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, default=str), encoding="utf-8")


def sample_journal(name):
    directory = os.environ.get("LABBOOKING_EVIDENCE_DIR")
    lock = Lock()
    path = Path(directory) / (name + ".jsonl") if directory else None
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def append(event, **fields):
        if path:
            with lock, path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(dict(event=event, **fields), ensure_ascii=False) + "\n")

    return append


def test_sample_journal_preserves_completed_requests_on_interrupt(monkeypatch, tmp_path):
    monkeypatch.setenv("LABBOOKING_EVIDENCE_DIR", str(tmp_path))
    record = sample_journal("interrupted")
    with pytest.raises(RuntimeError):
        record("request", status=200)
        record("request", status=0)
        raise RuntimeError("interrupted after two samples")
    path = tmp_path / "interrupted.jsonl"
    assert [json.loads(row)["status"] for row in path.read_text(encoding="utf-8").splitlines()] == [200, 0]


def history_signature(lab):
    """Digest all booking columns in primary-key order on an independent connection."""
    row = lab.rows("""
        SELECT count(*) AS rows, encode(sha256(convert_to(
            coalesce(string_agg(to_jsonb(b)::text, chr(10) ORDER BY b.id), ''), 'UTF8'
        )), 'hex') AS sha256 FROM bookings AS b
    """)[0]
    return dict(row)


@contextmanager
def preserve_samples(meta, rounds, readings):
    read_report = {"environment": meta, "samples": readings, "p95_ms": None}
    try:
        yield read_report
    finally:
        # The executor has joined before this runs, including when a worker failed.
        evidence("nfr-01", dict(environment=meta, rounds=rounds))
        evidence("nfr-02", read_report)


def measured(browser, method, path, form=None):
    start = time.perf_counter_ns()
    error_type = None
    try:
        status, body = browser.request(method, path, form)
    except (OSError, http.client.HTTPException, UnicodeDecodeError) as error:
        status, body = 0, ""
        error_type = type(error).__name__
    finish = time.perf_counter_ns()
    sample = dict(actor=browser.name, status=status, start_ns=start, end_ns=finish,
                  ms=(finish-start)/1_000_000)
    if error_type:
        sample["error_type"] = error_type
    return sample, body


def create_round(lab, workers, clients, observer, record, device, user, journal):
    round_number = record["round"]
    day = date.fromisoformat(future(40)) + timedelta(days=round_number)
    record.update(device=device, day=day.isoformat(), slot="AM", sql_waiters=0)
    barrier = Barrier(20, timeout=15)
    def book(client):
        barrier.wait()
        result, body = measured(client, "POST", "/bookings", dict(csrf_token=client.token,
                                booking_date=day.isoformat(), slot="AM", device_id=device))
        record["samples"].append(result)
        result["occupied"] = result["status"] == 409 and f"设备 EQ-001 在 {day} 的 AM 时段已被预约。" in body
        journal("request", round=round_number, **result)

    params = dict(day=day, device=device, user=user)
    with lab.maintenance.connect() as gate:
        free = gate.scalar(text("""
            SELECT status='Available' AND CAST(:day AS date)>CURRENT_DATE AND NOT EXISTS
            (SELECT 1 FROM bookings WHERE device_id=:device AND booking_date=:day AND slot='AM')
            FROM devices WHERE id=:device
        """), params)
        journal("precheck", round=round_number, device=device, date=day.isoformat(), slot="AM",
               eligible_and_free=bool(free))
        assert free
        gate.execute(text("""
            INSERT INTO bookings(user_id,device_id,booking_date,slot,status,start_at,end_at)
            VALUES (:user,:device,:day,'AM','Confirmed',
                    (CAST(:day AS date)+TIME '08:00') AT TIME ZONE 'Asia/Shanghai',
                    (CAST(:day AS date)+TIME '12:00') AT TIME ZONE 'Asia/Shanghai')
        """), params)
        futures = []
        try:
            for client in clients:
                futures.append(workers.submit(book, client))
            deadline = time.monotonic()+7
            while record["sql_waiters"] < 20 and time.monotonic() < deadline:
                count = observer.scalar(text("""
                    SELECT count(*) FROM pg_stat_activity WHERE datname=current_database()
                    AND usename=current_user AND state='active' AND wait_event_type='Lock'
                    AND query ILIKE 'INSERT INTO bookings%' AND cardinality(pg_blocking_pids(pid))>0
                """))
                record["sql_waiters"] = max(record["sql_waiters"], count)
                if record["sql_waiters"] < 20:
                    time.sleep(0.01)
            journal("comparison_gate", round=round_number, sql_waiters=record["sql_waiters"])
        finally:
            gate.rollback()
            wait(futures)
            # This exact slot was empty before the gate. All participating requests have stopped.
            with gate.begin():
                slot = "device_id=:device AND booking_date=:day AND slot='AM'"
                record["final"] = list(gate.scalars(text(f"SELECT status FROM bookings WHERE {slot}"), params))
                gate.execute(text(f"DELETE FROM bookings WHERE {slot}"), params)
                clean = gate.scalar(text(f"SELECT count(*) FROM bookings WHERE {slot}"), params)
            record["after_cleanup"] = clean
            journal("round_result", round=round_number, final=record["final"], after_cleanup=clean)
    for job in futures:
        job.result()


def test_load_profiles(system):
    from labbooking.extensions import db

    lab = system
    record_bookings = sample_journal("nfr-01-requests")
    record_reads = sample_journal("nfr-02-requests")
    accounts, password = seed(lab)
    assert lab.rows("SELECT count(*) AS n FROM devices")[0]["n"] == 100
    baseline = history_signature(lab)
    assert baseline["rows"] == 1000
    history_query = "SELECT id,user_id,device_id,booking_date,slot,status,start_at,end_at FROM bookings ORDER BY id"
    history_before = [dict(row) for row in lab.rows(history_query)]
    assert len(history_before) == 1000
    evidence("nfr-01-history-before", history_before)
    device = lab.rows("SELECT id FROM devices WHERE code='EQ-001'")[0]["id"]
    user = lab.rows("SELECT id FROM users WHERE username='reader'")[0]["id"]
    meta = dict(commit=os.getenv("GITHUB_SHA") or os.getenv("LABBOOKING_TEST_COMMIT"),
                machine=platform.platform(), threads=24,
                pool_size=24, overflow=0, process_count=1, devices=100, history=1000,
                postgres=lab.rows("SHOW server_version")[0]["server_version"],
                max_connections=lab.rows("SHOW max_connections")[0]["max_connections"], history_before=baseline)
    rounds, readings = [], []
    with (preserve_samples(meta, rounds, readings) as read_report, serve(lab.app) as port,
          ThreadPoolExecutor(max_workers=20) as workers):
        clients = [Browser(port, account["username"], password) for account in accounts]
        with lab.app.app_context(), db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as observer:
            for index in range(50):
                record = dict(round=index, samples=[])
                rounds.append(record)
                create_round(lab, workers, clients, observer, record, device, user, record_bookings)
                record["history_after"] = history_signature(lab)
                assert record["history_after"] == baseline, f"Booking history changed after round {index}"
        # Login and one full preflight per client precede the measured reads.
        for client in clients:
            assert client.request("GET", "/devices")[0] == 200
        expected = [(f"EQ-{i:03}", f"仪器-{i}", f"房间-{i}", "Disabled" if i%5==0 else "Available")
                    for i in range(1,101)]
        sync = Barrier(20, timeout=30)
        def reads(index):
            client = clients[index]
            sync.wait()
            for sequence in range(50):
                result, body = measured(client, "GET", "/devices")
                result.update(sequence=sequence, correct=False)
                readings.append(result)
                rows = re.findall(r"<tr><td><strong>(.*?)</strong><small>(.*?)</small></td><td>(.*?)</td>"
                                  r'<td><span class="state (Available|Disabled)">', body)
                phones = re.findall(r"(?<![0-9])1[3-9][0-9]{9}(?![0-9])", body)
                result["correct"] = (
                    result["status"] == 200 and [(c,n,l,s) for n,c,l,s in rows] == expected
                    and phones == [accounts[index]["phone"]] and client.name in body)
                record_reads("request", **result)
        futures = [workers.submit(reads, index) for index in range(20)]
        for job in futures:
            job.result()
        assert len(readings) == 1000 and all(row["correct"] for row in readings)
        p95 = sorted(row["ms"] for row in readings)[math.ceil(0.95*len(readings))-1]
        read_report["p95_ms"] = p95
        read_report["history_after"] = history_signature(lab)
        assert read_report["history_after"] == baseline
    print(f"NFR-02: {len(readings)} requests, P95 {p95:.2f} ms")
    assert len(rounds) == 50
    for item in rounds:
        assert item["sql_waiters"] == 20 and item["final"] == ["Confirmed"] and item["after_cleanup"] == 0
        assert sum(r["status"] == 303 for r in item["samples"]) == 1
        assert sum(r["occupied"] for r in item["samples"]) == 19
    history_after = [dict(row) for row in lab.rows(history_query)]
    evidence("nfr-01-history-after", history_after)
    assert history_after == history_before
    assert p95 <= 1000
