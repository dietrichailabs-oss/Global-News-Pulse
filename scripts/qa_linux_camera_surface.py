"""Test-only real X11 media-panel surface regression; no provider traffic.

Replace the initial provider navigation with about:blank ONLY in this test
process. The actual source consent/start/widget/profile/renderer path is used.
Run in an isolated network namespace with the normal Chromium sandbox enabled.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

from PySide6.QtCore import QCoreApplication, QEvent, QTimer, QUrl
from PySide6.QtWidgets import QApplication, QMessageBox
from global_pulse import linux_live_camera as linux
from global_pulse.single_media import MediaPanel

out=pathlib.Path(sys.argv[1])
app=QApplication([])
app.setQuitOnLastWindowClosed(False)
assert app.platformName()=="xcb" and os.getuid()!=0
linux._session_guard()
report={"scope":"Real source MediaPanel + pinned Qt, X11, offline marker substituted for provider navigation",
        "status":"FAIL","live_video":"NOT RUN"}
def spin(predicate,seconds=15):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        app.processEvents()
        QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
        if predicate():return True
        time.sleep(.025)
    return False
panel=MediaPanel()
panel.resize(1250,850)
panel.show()
panel.tabs.setCurrentWidget(panel.camera_page)
panel.camera_search.setText("Brighton & Seacliff Yacht Club")
spin(lambda:panel.isVisible() and panel.camera.isVisible())
assert panel.camera._current()["id"]=="bsyc-seacliff-live"
tile=panel.camera
original=linux._make_browser
sessions=[]
navigations=[]
def browser(parent,policy):
    session=original(parent,policy)
    sessions.append(session)
    view=session[0]
    real_set_url=view.setUrl
    def local_url(url):
        if url.toString()==policy.page:
            navigations.append("approved provider navigation substituted with local blank")
            return real_set_url(QUrl("about:blank"))
        assert url.toString()=="about:blank"
        return real_set_url(url)
    view.setUrl=local_url
    return session
linux._make_browser=browser
def connect():
    def consent():
        dialog=app.activeModalWidget()
        assert isinstance(dialog,QMessageBox)
        assert dialog.windowTitle()=="Connect to public camera?"
        dialog.button(QMessageBox.StandardButton.Yes).click()
    QTimer.singleShot(250,consent)
    return tile.watch()
try:
    report["anchor_present"]=getattr(panel,"_linux_compositor_anchor",None) is not None
    report["initial_generation"]=tile._camera_request_generation
    assert not sessions and not navigations
    started=connect()
    report["returned_start"]=bool(started)
    report["after_generation"]=tile._camera_request_generation
    report["retained_camera"]=tile.camera is not None
    assert started and tile.camera is not None and tile.camera.active, "Camera was retired during actual Qt browser startup"
    camera=tile.camera
    view,page,profile,interceptor=camera._session
    assert spin(lambda:camera.active and "page loaded" in camera.message.text().lower()), camera.message.text()
    assert profile.isOffTheRecord() and len(sessions)==len(navigations)==1
    marker=[]
    page.runJavaScript("document.body.textContent='GLOBAL PULSE OFFLINE QA MARKER'; document.body.textContent",marker.append)
    assert spin(lambda:bool(marker)) and marker==["GLOBAL PULSE OFFLINE QA MARKER"]
    pid=page.renderProcessPid()
    assert pid>0
    proc=pathlib.Path("/proc")/str(pid)
    status=dict(line.split(":",1) for line in (proc/"status").read_text().splitlines() if ":" in line)
    report["sandbox"]={k:status[k].strip() for k in ("Seccomp","NoNewPrivs")}
    assert report["sandbox"]=={"Seccomp":"2","NoNewPrivs":"1"}
    cmd=(proc/"cmdline").read_bytes().split(b"\0")
    assert not any(x in {b"--no-sandbox",b"--disable-setuid-sandbox",b"--disable-web-security"} for x in cmd)
    report["offline_renderer_marker"]=True
    app.primaryScreen().grabWindow(0).save(str(out.with_suffix(".png")))
    destroyed=[]
    page.destroyed.connect(lambda *_:destroyed.append("page"))
    profile.destroyed.connect(lambda *_:destroyed.append("profile"))
    # A real user hide must still stop immediately. Do not suppress hide events.
    panel.hide()
    assert tile.camera is None and not camera.active and interceptor.retired
    assert spin(lambda:destroyed==["page","profile"])
    panel.show()
    spin(lambda:panel.isVisible())
    assert tile.camera is None and len(sessions)==1
    report["explicit_hide_retires"]=True
    report["retirement"]=destroyed
    assert connect() and tile.camera is not None
    second=tile.camera
    assert spin(lambda:second.active and "page loaded" in second.message.text().lower())
    panel.tabs.setCurrentWidget(panel.radio)
    assert tile.camera is None and not second.active
    panel.tabs.setCurrentWidget(panel.camera_page)
    spin(lambda:panel.camera.isVisible())
    assert tile.camera is None and len(sessions)==2
    report["tab_switch_retires"]=True
    report["status"]="PASS"
finally:
    panel.shutdown()
    panel.close()
    linux._make_browser=original
    out.write_text(json.dumps(report,indent=2)+"\n")
    print("CAMERA_SURFACE_PROBE",json.dumps(report,sort_keys=True),flush=True)
