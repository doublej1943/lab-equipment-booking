"""Failure-path checks for the load harness, using only its disposable fixture."""
import json

import pytest
from sqlalchemy import text
from . import test_load as load


@pytest.fixture(scope="module")
def seeded(system):
    return load.seed(system)


@pytest.fixture
def lab(system, seeded, monkeypatch, tmp_path):
    monkeypatch.setattr(load, "seed", lambda _: seeded)
    monkeypatch.setenv("LABBOOKING_EVIDENCE_DIR", str(tmp_path))
    return system


def test_history_change_with_same_count_is_reported(lab, monkeypatch, tmp_path):
    original = load.create_round
    first_id = lab.rows("SELECT min(id) AS id FROM bookings")[0]["id"]
    calls = 0

    def change_one_row(*args):
        nonlocal calls
        calls += 1
        if calls > 1:
            pytest.fail("The next round started with changed historical data")
        original(*args)
        with lab.maintenance.begin() as conn:
            conn.execute(text("UPDATE bookings SET status='Cancelled' WHERE id=:id"), {"id": first_id})

    monkeypatch.setattr(load, "create_round", change_one_row)
    try:
        with pytest.raises(AssertionError, match="Booking history changed after round 0"):
            load.test_load_profiles(lab)
        report = json.loads((tmp_path / "nfr-01.json").read_text(encoding="utf-8"))
        before, after = report["environment"]["history_before"], report["rounds"][0]["history_after"]
        assert before["rows"] == after["rows"] == 1000
        assert before["sha256"] != after["sha256"]
        assert len(report["rounds"][0]["samples"]) == 20
    finally:
        with lab.maintenance.begin() as conn:
            conn.execute(text("UPDATE bookings SET status='Confirmed' WHERE id=:id"), {"id": first_id})


@pytest.mark.parametrize("phase", ["POST", "GET"])
def test_worker_failure_keeps_completed_samples(lab, monkeypatch, tmp_path, phase):
    original = load.measured
    requests = 0

    def interrupt_one_worker(browser, method, *args):
        nonlocal requests
        if method == phase and browser.name == "load-00":
            requests += 1
            if requests == (1 if phase == "POST" else 2):
                raise RuntimeError("injected worker interruption")
        return original(browser, method, *args)

    if phase == "GET":
        # Exercise the read workers directly; the write failure is tested separately.
        monkeypatch.setattr(load, "create_round", lambda *args: None)
    monkeypatch.setattr(load, "measured", interrupt_one_worker)
    baseline = load.history_signature(lab)
    try:
        with pytest.raises(RuntimeError, match="injected worker interruption"):
            load.test_load_profiles(lab)
        if phase == "POST":
            report = json.loads((tmp_path / "nfr-01.json").read_text(encoding="utf-8"))
            samples = report["rounds"][0]["samples"]
            assert len({s["actor"] for s in samples}) == len(samples) == 19
            assert report["rounds"][0]["final"] == ["Confirmed"]
            assert report["rounds"][0]["after_cleanup"] == 0
            assert load.history_signature(lab) == baseline
        else:
            report = json.loads((tmp_path / "nfr-02.json").read_text(encoding="utf-8"))
            samples = report["samples"]
            assert len({(s["actor"], s["sequence"]) for s in samples}) == len(samples) == 951
            assert report["p95_ms"] is None
    finally:
        # The interrupted POST round may leave a new slot occupied in this private fixture.
        if phase == "POST":
            with lab.maintenance.begin() as conn:
                conn.execute(text("DELETE FROM bookings WHERE booking_date >= CURRENT_DATE "
                                  "AND device_id=(SELECT id FROM devices WHERE code='EQ-001') AND slot='AM'"))
