import json
import os
from pathlib import Path

from tests.support import csrf


def test_success_notice_survives_head_until_catalog_get(system):
    manager, _ = system.client("manager")
    form = manager.get("/admin/devices/new")
    response = manager.post("/admin/devices", data={
        "code": "Review  spacing", "name": "Review name", "location": "Review room",
        "status": "Available", "csrf_token": csrf(form),
    })
    head = manager.head("/devices")
    catalog = manager.get("/devices")
    result = {"post_http": response.status_code, "head_http": head.status_code,
              "get_http": catalog.status_code, "notice_visible_after_head": "设备已新增。" in catalog.text,
              "preformatted_code_cell": "<pre>Review  spacing</pre>" in catalog.text}
    output = Path(os.environ["LABBOOKING_EXPERIMENT_REVIEW_OUT"]) / (
        os.environ["LABBOOKING_REVIEW_SNAPSHOT"] + "-confirmation.json"
    )
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    assert response.status_code == 303 and head.status_code == catalog.status_code == 200
    assert result["notice_visible_after_head"]
