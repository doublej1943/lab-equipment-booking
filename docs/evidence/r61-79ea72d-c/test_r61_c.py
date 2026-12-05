"""Independent R-61 boundary checks using synthetic accounts."""
import json,os,re
from dataclasses import asdict
from pathlib import Path
from labbooking.auth import services as auth
from labbooking.devices import services as devices
from tests.support import future

def test_r61_identity_data_is_request_local(system,monkeypatch):
    lab=system
    reader,_=lab.client('reader');admin,_=lab.client('manager');anon,_=lab.client()
    device=lab.device()
    calls=[]
    real_account=auth.account_info;real_catalog=devices.catalog
    def account(actor):
        assert set(asdict(actor))=={'id','role'}
        info=real_account(actor)
        assert set(info)=={'username','phone'}
        calls.append(('account',actor.id))
        return info
    def catalog(actor):
        assert set(asdict(actor))=={'id','role'}
        rows=real_catalog(actor)
        assert all(set(row)=={'id','code','name','location','status'} for row in rows)
        assert all(phone not in str(rows) for phone in lab.phones.values())
        calls.append(('catalog',actor.id))
        return rows
    monkeypatch.setattr(auth,'account_info',account)
    monkeypatch.setattr(devices,'catalog',catalog)
    for client,path,expected in [(anon,'/devices',302),(reader,'/bookings',200),(admin,'/admin/bookings',200),(reader,f'/devices/{device}/availability?date={future()}',200),(reader,'/admin/devices/new',403),(admin,'/admin/devices/new',200)]:
        assert client.get(path).status_code==expected and calls==[]
    for client,name in [(reader,'reader'),(admin,'manager')]:
        response=client.get('/devices?username=other&user_id=2&account=other&phone=13900000002')
        assert response.status_code==200
        assert [x[0] for x in calls]==['account','catalog'] and calls[0][1]==calls[1][1]
        assert re.findall(r'(?<!\d)1[3-9]\d{9}(?!\d)',response.text)==[lab.phones[name]]
        with client.session_transaction() as session:
            assert all(phone not in str(dict(session)) for phone in lab.phones.values())
            assert not any(k in session for k in ('phone','account','username','role'))
        cookie=client.get_cookie('session').value
        decoded=lab.app.session_interface.get_signing_serializer(lab.app).loads(cookie)
        assert all(phone not in str(decoded) and phone not in cookie for phone in lab.phones.values())
        calls.clear()
    path=Path(os.environ['C_INTEGRATION_EVIDENCE'])/'r61-checks.json'
    path.write_text(json.dumps({'two_roles_own_account':True,'forged_targets_ignored':True,'six_non_catalog_or_denied_requests_no_account_fetch':True,'account_before_catalog_same_actor':True,'phone_absent_from_actor_catalog_session_decoded_cookie':True}),encoding='utf-8')
