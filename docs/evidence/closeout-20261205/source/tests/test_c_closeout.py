"""Bounded C closeout checks; real PostgreSQL, synthetic users only."""
import json,os,time
from pathlib import Path
import pytest
from sqlalchemy import event
from sqlalchemy.exc import OperationalError
from labbooking.extensions import db
from tests.support import future

def record(**data):
    path=Path(os.environ['C_CLOSEOUT_EVIDENCE'])/'risk-cases.jsonl'
    with path.open('a',encoding='utf-8') as f:
        f.write(json.dumps(data,ensure_ascii=False)+'\n')

def snapshot(lab):
    return [lab.rows('SELECT * FROM '+table+' ORDER BY id') for table in ('users','devices','bookings')]

def test_auth_query_failure_is_safe(system,monkeypatch,caplog):
    from labbooking.auth import services
    lab=system
    client,token=lab.client()
    before=snapshot(lab)
    def fail(*args):
        raise OperationalError('C-private-query',{},RuntimeError('C-private-detail'))
    monkeypatch.setattr(services,'authenticate',fail)
    response=client.post('/login',data=dict(csrf_token=token,username='reader',password=lab.passwords['reader']))
    assert response.status_code==503 and snapshot(lab)==before
    for secret in ['C-private-query','C-private-detail',*lab.passwords.values(),*lab.phones.values()]:
        assert secret not in response.text and secret not in caplog.text
    assert client.get('/bookings').status_code==302
    record(case='authentication-query-error',http=503,db_unchanged=True,private=True)

@pytest.mark.parametrize('sqlstate,status',[('23503',500),('23514',500),('23505',500),('40P01',503),('57014',503),('55P03',503),('53300',503)])
def test_non_slot_database_errors_are_not_conflicts(system,sqlstate,status,caplog):
    lab=system
    client,token=lab.client('reader')
    device=lab.device()
    before=snapshot(lab)
    with lab.app.app_context(): engine=db.engine
    def inject(conn,cursor,statement,parameters,context,executemany):
        if statement.startswith('INSERT INTO bookings'):
            return "DO $$ BEGIN RAISE EXCEPTION 'C-private-detail' USING ERRCODE = '"+sqlstate+"'; END $$", {}
        return statement,parameters
    event.listen(engine,'before_cursor_execute',inject,retval=True)
    try:
        response=client.post('/bookings',data=dict(csrf_token=token,device_id=device,booking_date=future(),slot='AM'))
    finally:
        event.remove(engine,'before_cursor_execute',inject)
    assert response.status_code==status and snapshot(lab)==before
    for secret in ['C-private-detail',*lab.passwords.values(),*lab.phones.values()]:
        assert secret not in response.text and secret not in caplog.text
    record(case='non-slot-sqlstate',mechanism='server RAISE SQLSTATE; not a real deadlock or resource exhaustion',sqlstate=sqlstate,http=status,db_unchanged=True,private=True)

@pytest.mark.parametrize('enabled',[True,False])
def test_device_state_actual_commit_without_confirmation(system,monkeypatch,enabled):
    lab=system
    client,token=lab.client('manager')
    device=lab.device('Disabled' if enabled else 'Available')
    target='Available' if enabled else 'Disabled'
    before=lab.rows('SELECT * FROM devices WHERE id=:id',id=device)[0]
    with lab.app.app_context(): dialect=db.engine.dialect
    real=dialect.do_commit
    observed=[]
    def interrupt(connection):
        physical=connection.driver_connection
        physical.pgconn.send_query(b'COMMIT')
        deadline=time.monotonic()+5
        while physical.pgconn.flush()==1:
            assert time.monotonic()<deadline
            time.sleep(.001)
        while time.monotonic()<deadline:
            if lab.rows('SELECT status FROM devices WHERE id=:id',id=device)[0]['status']==target:
                observed.append(target)
                break
            time.sleep(.005)
        assert observed==[target]
        physical.close()
        real(connection)
    with monkeypatch.context() as patch:
        patch.setattr(dialect,'do_commit',interrupt)
        response=client.post(f'/admin/devices/{device}/'+('enable' if enabled else 'disable'),data=dict(csrf_token=token))
    assert response.status_code==503 and '尚未确认' in response.text and 'href="/devices"' in response.text
    after=lab.rows('SELECT * FROM devices WHERE id=:id',id=device)[0]
    assert dict(before,status=target)==dict(after)
    page=client.get('/devices')
    assert page.status_code==200 and before['code'] in page.text
    record(case='device-unknown-commit',operation='enable' if enabled else 'disable',http=503,mechanism='real COMMIT sent; independent visibility; confirmation unread',observed=observed,other_fields_unchanged=True,recovery_http=200)

def test_missing_resource_paths_are_safe(system):
    lab=system
    user,ut=lab.client('reader')
    admin,at=lab.client('manager')
    before=snapshot(lab)
    missing=2147483647
    paths=[(admin,'GET',f'/admin/devices/{missing}/edit',None),
           (admin,'POST',f'/admin/devices/{missing}/edit',dict(csrf_token=at,name='valid',location='valid')),
           (admin,'POST',f'/admin/devices/{missing}/enable',dict(csrf_token=at)),
           (admin,'POST',f'/admin/devices/{missing}/disable',dict(csrf_token=at)),
           (user,'GET',f'/devices/{missing}/availability?date={future()}',None),
           (user,'GET',f'/bookings/{missing}',None),
           (user,'POST',f'/bookings/{missing}/cancel',dict(csrf_token=ut)),
           (admin,'GET',f'/admin/devices/{missing}/affected-bookings',None),
           (admin,'GET',f'/admin/bookings/{missing}/coordination',None)]
    for client,method,path,data in paths:
        response=client.get(path) if method=='GET' else client.post(path,data=data)
        assert response.status_code==404 and snapshot(lab)==before
        assert all(x not in response.text for x in [*lab.passwords.values(),*lab.phones.values()])
        record(case='missing-resource',method=method,path=path,http=404,db_unchanged=True,private=True)

@pytest.mark.parametrize('operation',['availability','all_bookings'])
def test_read_query_failure_is_safe(system,monkeypatch,caplog,operation):
    from labbooking.bookings import services
    lab=system
    client,_=lab.client('reader' if operation=='availability' else 'manager')
    device=lab.device()
    before=snapshot(lab)
    def fail(*args):
        raise OperationalError('C-private-query',{},RuntimeError('C-private-detail'))
    monkeypatch.setattr(services,operation,fail)
    path=f'/devices/{device}/availability?date={future()}' if operation=='availability' else '/admin/bookings'
    response=client.get(path)
    assert response.status_code==503 and snapshot(lab)==before
    for secret in ['C-private-query','C-private-detail',*lab.passwords.values(),*lab.phones.values()]:
        assert secret not in response.text and secret not in caplog.text
    record(case='read-query-error',operation=operation,http=503,private=True,db_unchanged=True)
