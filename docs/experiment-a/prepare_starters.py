from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

BASE = "5233cb98fef2f92f42ef223ca8e301151e55ea70"
SKELETON = "a93f086"
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(sys.argv[1]).resolve()

SHARED = (
    "alembic.ini", "assets/app.css", "conda-win-64.lock", "environment.yml",
    "package.json", "package-lock.json", "labbooking/__init__.py",
    "labbooking/actor.py", "labbooking/auth/models.py", "labbooking/auth/passwords.py",
    "labbooking/auth/routes.py", "labbooking/auth/services.py", "labbooking/bookings/models.py",
    "labbooking/config.py", "labbooking/devices/models.py", "labbooking/errors.py",
    "labbooking/extensions.py", "labbooking/time_rules.py", "labbooking/web.py",
    "labbooking/templates/login.html", "labbooking/templates/error.html",
    "labbooking/static/app.css", "labbooking/static/flask-conical.svg", "labbooking/static/lucide-LICENSE.txt",
    "migrations/env.py", "migrations/script.py.mako", "migrations/versions/0000_accounts_devices.py",
    "migrations/versions/0001_booking_schema.py", "migrations/versions/0002_runtime_grants.py",
    "tests/__init__.py", "tests/conftest.py", "tests/support.py", "tools/verify_runtime.py",
)

STARTER = {
    "labbooking/devices/services.py": """from sqlalchemy import select
from labbooking.extensions import db
from .models import Device


def catalog(actor):
    actor.require("user", "admin")
    columns = (Device.id, Device.code, Device.name, Device.location, Device.status)
    return db.session.execute(select(*columns).order_by(Device.code, Device.id)).mappings().all()
""",
    "labbooking/devices/routes.py": """from flask import Blueprint, render_template
from labbooking.auth.services import account_info
from labbooking.web import access
from . import services

devices = Blueprint("devices", __name__)


@devices.get("/devices")
@access("user", "admin")
def catalog(actor):
    return render_template("devices.html", rows=services.catalog(actor),
                           account=account_info(actor), role=actor.role)
""",
    "labbooking/templates/base.html": """{% macro token() %}<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">{% endmacro %}
<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{% block title %}LabBooking{% endblock %}</title>
<link rel="stylesheet" href="{{ url_for('static', filename='app.css') }}"></head>
<body><header><a href="{{ url_for('devices.catalog') }}">LabBooking · 设备目录</a>
{% if role %}<form method="post" action="{{ url_for('auth.logout') }}">{{ token() }}<button>退出</button></form>{% endif %}
</header><main>{% block content %}{% endblock %}</main></body></html>
""",
    "labbooking/templates/devices.html": """{% extends "base.html" %}{% block title %}设备目录{% endblock %}
{% block content %}<h1>设备目录</h1>
<p>当前账号 {{ account.username }} {{ account.phone }}</p>
<table><thead><tr><th>设备代码</th><th>名称</th><th>位置</th><th>状态</th></tr></thead>
<tbody>{% for d in rows %}<tr><td>{{ d.code }}</td><td>{{ d.name }}</td><td>{{ d.location }}</td><td>{{ d.status }}</td></tr>
{% else %}<tr><td colspan="4">暂无设备。</td></tr>{% endfor %}</tbody></table>
{% endblock %}
""",
    "tests/test_starter.py": """def test_login_and_read_only_catalog(system):
    device = system.device()
    code = system.rows("SELECT code FROM devices WHERE id=:id", id=device)[0]["code"]
    client, _ = system.client("manager")
    page = client.get("/devices")
    assert page.status_code == 200 and code in page.text
""",
    ".gitignore": "__pycache__/\n.pytest_cache/\n.venv/\nnode_modules/\n.env\n",
}

PLANNING = (
    "_bmad-output/planning-artifacts/project-context.md",
    "_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/prd.md",
    "_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/architecture.md",
    "_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/ARCHITECTURE-SPINE.md",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def source(path, commit=BASE):
    return git("show", f"{commit}:{path}")


def put(target, path, content):
    file = target / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(content)


x, y = (OUTPUT / name for name in ("X-BMAD", "Y-Direct"))
for case in (x, y):
    if case.exists():
        raise SystemExit(f"Start directory already exists: {case}")
for case in (x, y):
    case.mkdir(parents=True)
shared = {path: source(path) for path in SHARED}
shared.update({path: content.encode("utf-8") for path, content in STARTER.items()})
booking_routes = source("labbooking/bookings/routes.py", SKELETON)
shared["labbooking/bookings/routes.py"] = booking_routes.replace(
    b"from flask import Blueprint\n", b"from flask import Blueprint\nfrom . import models as _models\n"
)
# The error template's production history link calls an endpoint absent from the scaffold.
template = shared["labbooking/templates/error.html"].decode("utf-8")
shared["labbooking/templates/error.html"] = re.sub(
    r"{% if show_history %}.*?{% endif %}", "", template
).encode("utf-8")

for case in (x, y):
    for path, content in shared.items():
        put(case, path, content)
    subprocess.run(["git", "init", "-q", "-b", "experiment-start"], cwd=case, check=True)

installed = git("ls-tree", "-r", "--name-only", BASE, "_bmad", ".agents/skills/bmad-build").decode().splitlines()
for path in (*PLANNING, *installed):
    put(x, path, source(path))
epics_path = "_bmad-output/planning-artifacts/epics.md"
epics = source(epics_path).decode("utf-8")
for number, target in (
    ("2.1", x / "_bmad-output" / "implementation-artifacts" / "2-1-create-device.md"),
    ("2.2", OUTPUT / "review-only" / "2-2-edit-device.md"),
):
    story = re.search(rf"^### Story {re.escape(number)}[：:].*?(?=^<a id=|^### Story |\Z)",
                      epics, re.M | re.S).group().strip()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(story + "\n", encoding="utf-8")
for path in PLANNING:
    put(OUTPUT / "review-only", path, source(path))

commits = {}
for name, case in (("X", x), ("Y", y)):
    subprocess.run(["git", "-c", "core.autocrlf=false", "add", "--all"], cwd=case, check=True)
    subprocess.run(["git", "-c", "user.name=LabBooking C preparation", "-c",
                    "user.email=labbooking-prep@users.noreply.github.com",
                    "-c", "commit.gpgsign=false", "commit", "-qm", "Record isolated experiment starter"],
                   cwd=case, check=True)
    commits[name] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=case, text=True).strip()
    assert subprocess.check_output(["git", "rev-list", "--count", "HEAD"], cwd=case, text=True).strip() == "1"
    for path, content in shared.items():
        assert (case / path).read_bytes() == content
assert {p.relative_to(y).as_posix() for p in y.rglob("*") if p.is_file() and ".git" not in p.relative_to(y).parts} == set(shared)

manifest = {
    "upstream": BASE, "historical_skeleton": git("rev-parse", SKELETON).decode().strip(),
    "starter_commits": commits, "x_planning": list(PLANNING),
    "adapted": sorted(set(STARTER) | {"labbooking/templates/error.html", "labbooking/bookings/routes.py"}),
    "shared_sha256": {path: sha256(content).hexdigest() for path, content in sorted(shared.items())},
}
(OUTPUT / "starter-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"output": str(OUTPUT), "starter_commits": commits, "shared_files": len(shared)}, indent=2))
