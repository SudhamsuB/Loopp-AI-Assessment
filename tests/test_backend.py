import json,os,tempfile
from pathlib import Path
os.environ['SQLITE_PATH']=str(Path(tempfile.mkdtemp())/'test.db')
os.environ['OPENAI_API_KEY']=''
os.environ['DATABASE_URL']=''
from fastapi.testclient import TestClient
from backend.main import app
client=TestClient(app)
def session(tier='professional'):
    d=client.post('/sessions',json={'persona':tier}).json();return d['id'],{'Authorization':'Bearer '+d['token']}
def turn(s,h,text,fault='',mode='chat'):
    r=client.post(f'/sessions/{s}/turn',headers=h,json={'text':text,'fault':fault,'mode':mode});assert r.status_code==200,r.text
    return [json.loads(l[6:]) for l in r.text.splitlines() if l.startswith('data: ')]
def find(events,kind):return next(e for e in events if e['type']==kind)
def test_health():assert client.get('/health').json()['ok']
def test_auth():
    s,h=session();assert client.get(f'/sessions/{s}').status_code==401
    s2,h2=session();assert client.get(f'/sessions/{s}',headers=h2).status_code==401
def test_grounding():
    s,h=session();e=turn(s,h,'What features are in Professional?');assert '[public-plans]' in find(e,'answer')['text'];assert find(e,'metrics')['latency_ms']>=0
def test_upgrade_and_idempotency():
    s,h=session();e=turn(s,h,'Upgrade my subscription to Enterprise');p=find(e,'pending')['action'];assert len([x for x in e if x['type']=='step' and x['status']=='complete'])>=4
    payload={'action_id':p['id'],'approved':True,'mode':'voice'}
    r=client.post(f'/sessions/{s}/approve',headers=h,json=payload);assert r.status_code==200;assert not r.json()['duplicate']
    assert client.post(f'/sessions/{s}/approve',headers=h,json=payload).json()['duplicate']
    d=client.get(f'/sessions/{s}',headers=h).json();assert d['tier']=='enterprise';assert d['messages'][-1]['mode']=='voice'
def test_restricted():
    s,h=session('enterprise');e=turn(s,h,'Cancel my subscription');assert not any(x['type']=='pending' for x in e);assert 'ticket' in find(e,'answer')['text']
def test_stop_pending():
    s,h=session();p=find(turn(s,h,'Cancel my subscription'),'pending')['action'];client.post(f'/sessions/{s}/stop',headers=h,json={});assert client.post(f'/sessions/{s}/approve',headers=h,json={'action_id':p['id'],'approved':True}).status_code==409
def test_faults():
    for f in ['tool','timeout','rate_limit']:
        s,h=session();e=turn(s,h,'Upgrade my subscription',f);assert find(e,'error');assert 'ticket' in find(e,'answer')['text'];assert not any(x['type']=='pending' for x in e)
def test_out_of_scope():
    s,h=session();assert 'outside' in find(turn(s,h,'What is the weather in Tokyo?'),'answer')['text']
def test_decline():
    s,h=session('basic');p=find(turn(s,h,'Upgrade my subscription'),'pending')['action'];r=client.post(f'/sessions/{s}/approve',headers=h,json={'action_id':p['id'],'approved':False});assert r.status_code==200;assert client.get(f'/sessions/{s}',headers=h).json()['tier']=='basic'
def test_trace_isolation():
    s,h=session();run=find(turn(s,h,'What support plans exist?'),'start')['run_id'];assert client.get(f'/sessions/{s}/runs/{run}',headers=h).status_code==200
    s2,h2=session();assert client.get(f'/sessions/{s2}/runs/{run}',headers=h2).status_code==404
