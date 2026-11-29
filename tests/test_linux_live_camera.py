"""Linux finite camera policy and lifecycle, offline inert browser fixtures."""
import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")

import pytest
from PySide6.QtCore import QObject,Signal
from PySide6.QtWidgets import QApplication,QWidget
from global_pulse.camera_context import camera_catalog
from global_pulse import linux_live_camera as linux

ROWS=[r for r in camera_catalog() if r.get("playback")=="live_video"]

@pytest.mark.parametrize("row",ROWS,ids=lambda r:r["id"])
def test_exact_original_page_and_finite_hosts(row):
    policy=linux.CameraPolicy(dict(row,player_url="https://evil.invalid/"))
    assert policy.page==row["player_url"]
    assert policy.exact_page(policy.page+"#player")
    assert policy.request_allowed(policy.page,main=True)
    for other in ROWS:
        if other["id"]!=row["id"]:
            assert not policy.exact_page(other["player_url"])
    assert not policy.exact_page(policy.page+"?other=1")
    assert not policy.exact_page(policy.page+"/other")
    for host in policy.hosts:
        assert policy.request_allowed("https://"+host+"/asset")
        assert policy.request_allowed("wss://"+host+"/socket")
        assert not policy.request_allowed("https://"+host+".invalid/asset")
        assert not policy.request_allowed("https://"+host+":8443/asset")
        assert not policy.request_allowed("https://user:pass@"+host+"/asset")
    for host in policy.frames:
        assert policy.frame_allowed("https://"+host+"/provider-player")
    assert policy.request_allowed("blob:"+policy.page+"/uuid")
    assert not policy.request_allowed("blob:https://unreviewed.invalid/uuid")
    assert policy.request_allowed("data:image/png;base64,AA",local_resource=True)
    assert not policy.request_allowed("data:text/html,unsafe",main=True)
    assert not policy.request_allowed("data:text/html,unsafe",frame=True)

@pytest.mark.parametrize("url",[
    "http://gpcl.com.au/","https://www.youtube.com/","https://kiwisdr.com/",
    "https://127.0.0.1/","https://169.254.169.254/","https://[::1]/",
    "file:///etc/passwd","javascript:alert(1)","https://unreviewed.invalid/",
    "https://widget.coastalcoms.com:abc/","https://widget.coastalcoms.com./",
    "https://widget.coastalcoms.com\\@other.invalid/","https://widget.coastalcoms.com/\n",
])
def test_denied_url(url):
    for row in ROWS:
        policy=linux.CameraPolicy(row)
        assert not policy.request_allowed(url)
        assert not policy.request_allowed(url,main=True)
        assert not policy.request_allowed(url,frame=True)

def test_unknown_camera_refused():
    with pytest.raises(ValueError):
        linux.CameraPolicy(dict(ROWS[0],id="other"))

@pytest.mark.parametrize("key,value",[
    ("QTWEBENGINE_DISABLE_SANDBOX","1"),("QTWEBENGINE_CHROMIUM_FLAGS","--no-sandbox"),
    ("QTWEBENGINE_REMOTE_DEBUGGING","9222"),("QTWEBENGINEPROCESS_PATH","/tmp/other"),
])
def test_browser_overrides_refused(monkeypatch,key,value):
    monkeypatch.setattr(linux.sys,"platform","linux")
    monkeypatch.setattr(linux.os,"geteuid",lambda:1000)
    monkeypatch.setattr(linux.os,"getuid",lambda:1000)
    monkeypatch.setenv(key,value)
    with pytest.raises(RuntimeError):
        linux._session_guard()

def test_root_refused(monkeypatch):
    monkeypatch.setattr(linux.sys,"platform","linux")
    monkeypatch.setattr(linux.os,"geteuid",lambda:0)
    with pytest.raises(RuntimeError):
        linux._session_guard()

class FakeView(QWidget):
    loadFinished=Signal(bool)
    def __init__(self,parent):
        super().__init__(parent)
        self.urls=[]
        self.stops=0
    def setUrl(self,url):
        self.urls.append(url.toString())
    def stop(self):
        self.stops+=1

class FakePage(QObject):
    renderProcessTerminated=Signal(int,int)
    def __init__(self):
        super().__init__()
        self.muted=False
    def setAudioMuted(self,value):
        self.muted=value

class Interceptor:
    retired=False

@pytest.fixture
def player(monkeypatch):
    app=QApplication.instance() or QApplication([])
    sessions=[]
    monkeypatch.setattr(linux,"_session_guard",lambda:None)
    def fake(parent,policy):
        session=(FakeView(parent),FakePage(),object(),Interceptor())
        sessions.append(session)
        return session
    monkeypatch.setattr(linux,"_make_browser",fake)
    widget=linux.LinuxLiveCamera(ROWS[0])
    messages=[]
    widget.status_changed.connect(messages.append)
    yield widget,sessions,messages
    widget.shutdown()
    widget.deleteLater()
    app.processEvents()

def test_constructor_inert_and_explicit_idempotent_start(player):
    widget,sessions,messages=player
    assert not sessions and not widget.active
    assert widget.start() and widget.start()
    assert len(sessions)==1
    assert sessions[0][0].urls==[widget.policy.page]
    assert widget.deadline.isActive()

def test_loaded_page_not_playback_receipt(player):
    widget,sessions,messages=player
    widget.start()
    sessions[0][0].loadFinished.emit(True)
    assert widget.active and not widget.deadline.isActive()
    assert "video not verified" in messages[-1]

def test_stop_revokes_remote_policy_mutes_and_blank_page(player):
    widget,sessions,messages=player
    widget.start()
    view,page,profile,interceptor=sessions[0]
    widget.stop()
    widget.stop()
    assert interceptor.retired and page.muted and view.stops==1
    assert view.urls[-1]=="about:blank"
    assert not widget.active and not widget.deadline.isActive()

def test_failed_load_can_retry_stale_signal_ignored(player):
    widget,sessions,messages=player
    widget.start()
    old=sessions[0]
    old[0].loadFinished.emit(False)
    assert not widget.active and old[3].retired
    assert widget.start()
    last=messages[-1]
    old[0].loadFinished.emit(True)
    old[1].renderProcessTerminated.emit(1,1)
    assert messages[-1]==last and widget.active

def test_shutdown_is_terminal(player):
    widget,sessions,messages=player
    widget.start()
    widget.shutdown()
    assert widget.closed and not widget.active and not widget.start()
    assert len(sessions)==1 and sessions[0][3].retired

def test_renderer_failure_and_deadline(player):
    widget,sessions,messages=player
    widget.start()
    sessions[-1][1].renderProcessTerminated.emit(1,1)
    assert not widget.active and "renderer stopped" in messages[-1]
    assert widget.start()
    widget.deadline.timeout.emit()
    assert not widget.active and "timed out" in messages[-1]

def test_start_cannot_report_success_after_synchronous_retirement(player,monkeypatch):
    widget,sessions,messages=player
    original=FakeView.setUrl
    def set_url(view,url):
        original(view,url)
        if url.toString()==widget.policy.page:
            widget.stop()
    monkeypatch.setattr(FakeView,"setUrl",set_url)
    assert widget.start() is False
    assert not widget.active and widget._session is None
    assert sessions[0][3].retired and not widget.deadline.isActive()
