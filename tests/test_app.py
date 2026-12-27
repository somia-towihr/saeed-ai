import os, tempfile, sys, pathlib, shutil, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
TEST_DATA=tempfile.TemporaryDirectory()
os.environ.update(SAEED_DATA=TEST_DATA.name,SAEED_OWNER_CODE='test-only-owner-code-12345',SAEED_SESSION_SECRET='test-only-session-secret-123456789',GEMINI_API_KEY='test-not-a-real-key',SAEED_MONTHLY_LIMIT='3')
from fastapi.testclient import TestClient
import app
from video import render_video
from unittest.mock import patch

FIXTURE={'title':'How plants make food','scenes':[{'title':'Meet the leaf','narration':'A leaf acts like a tiny food factory. It collects light from the sun.','points':['Leaves collect sunlight','Chlorophyll absorbs light'],'source':''},{'title':'Make sugar','narration':'Plants use light energy, water and carbon dioxide to make sugar.','points':['Water comes from roots','Carbon dioxide enters leaves'],'source':''},{'title':'Release oxygen','narration':'Oxygen is released during photosynthesis. Plants use the sugar for energy and growth.','points':['Sugar supports growth','Oxygen is released'],'source':''}],'quiz':[{'question':'What supplies energy?','options':['Sunlight','Sound','Wind'],'answer':0,'explanation':'Light supplies energy for photosynthesis.'},{'question':'Which gas is released?','options':['Nitrogen','Oxygen','Helium'],'answer':1,'explanation':'Oxygen is released.'}],'note':'Test fixture, not a live AI response.'}
H={'X-Saeed-Request':'1'}
def test_workflow():
    c=TestClient(app.app)
    assert c.get('/').status_code==200
    assert c.get('/api/status').status_code==401
    assert c.post('/api/login',json={'code':'wrong'},headers=H).status_code==401
    assert c.post('/api/login',json={'code':app.OWNER},headers=H).status_code==200
    assert c.get('/api/status').json()['ai_configured']
    assert c.post('/api/lessons',data={'age':3,'level':'school','language':'en','topic':'plants'},headers=H).status_code==400
    assert c.post('/api/lessons',data={'age':12,'level':'school','language':'en','topic':'plants'},headers=H,files={'chapter':('bad.pdf',b'bad','application/pdf')}).status_code==400
    class FakeResponse:
        status_code=200
        def json(self):return {'candidates':[{'content':{'parts':[{'text':json.dumps(FIXTURE)}]}}]}
    with patch('app.httpx.post',return_value=FakeResponse()) as provider:
        r=c.post('/api/lessons',data={'age':12,'level':'school','language':'en','topic':'plants'},headers=H)
        assert r.status_code==200,r.text
        assert 'Learner age 12' in provider.call_args.kwargs['json']['contents'][0]['parts'][0]['text']
    lesson=r.json(); id=lesson['id']; assert c.get('/api/lessons').json()[0]['id']==id
    with patch('app.generate',return_value=FIXTURE['scenes'][0]):
        assert c.post(f'/api/lessons/{id}/explain',headers=H,json={'scene':0,'question':'Why?'}).status_code==200
    assert c.post(f'/api/lessons/{id}/explain',headers=H,json={'scene':4,'question':'Why?'}).status_code==400
    if app.voice_available('en'):
        r=c.post(f'/api/lessons/{id}/video',headers=H); assert r.status_code==200,r.text
        assert c.get(r.json()['url']).headers['content-type']=='video/mp4'
        assert c.post(f'/api/lessons/{id}/video',headers=H).status_code==200
        assert c.get('/api/status').json()['video_used']==1
    assert c.delete(f'/api/lessons/{id}',headers=H).status_code==200
    assert c.get(f'/api/lessons/{id}').status_code==404
    assert c.post('/api/logout',headers=H).status_code==200
    assert c.get('/api/status').status_code==401

def test_quota():
    app.reserve('test',1)
    import pytest
    with pytest.raises(app.HTTPException) as e: app.reserve('test',1)
    assert e.value.status_code==429
