"""Linux-only manual public camera view.

Finite original player pages, private off-the-record Qt WebEngine profile,
explicit user consent in MediaTile, no stream extraction or recording.
A loaded page is not proof of video playback or permission to redistribute it.
"""
from __future__ import annotations

import os
import sys
from urllib.parse import urlsplit

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from .live_camera import _canonical_camera

_LOCAL_BLANK = frozenset(("about:blank", "about:srcdoc"))


class CameraPolicy:
    def __init__(self, item):
        self.item = _canonical_camera(item)
        self.page = self.item["player_url"]
        self.hosts = frozenset(self.item["allowed_hosts"])
        self.frames = frozenset(self.item["allowed_frame_hosts"])

    @staticmethod
    def _parts(value):
        try:
            if (not isinstance(value, str) or not value or len(value)>8192
                    or "\\" in value or any(ord(ch)<32 or ord(ch)==127 for ch in value)):
                return None
            url = urlsplit(value)
            if (url.scheme not in {"https", "wss"} or url.port not in {None,443}
                    or url.username is not None or url.password is not None
                    or not url.hostname or not url.hostname.isascii()
                    or url.hostname.endswith(".")):
                return None
            return url
        except (ValueError, UnicodeError):
            return None

    def exact_page(self, value):
        url = self._parts(value)
        expected = urlsplit(self.page)
        return bool(url and url.scheme=="https" and url.hostname==expected.hostname
                    and url.path==expected.path and url.query==expected.query)

    def frame_allowed(self, value):
        if value in _LOCAL_BLANK:
            return True
        url = self._parts(value)
        return bool(url and url.scheme=="https" and url.hostname in self.frames)

    def request_allowed(self, value, *, main=False, frame=False, local_resource=False):
        if main:
            return value=="about:blank" or self.exact_page(value)
        if frame:
            return self.frame_allowed(value)
        if value in _LOCAL_BLANK:
            return True
        if value.startswith("data:"):
            return local_resource
        if value.startswith("blob:"):
            value=value[5:]
        url=self._parts(value)
        return bool(url and url.hostname in self.hosts)


def _session_guard():
    if sys.platform!="linux" or os.geteuid()==0 or os.getuid()!=os.geteuid():
        raise RuntimeError("Live cameras require an ordinary Linux desktop user")
    if os.environ.get("QTWEBENGINE_DISABLE_SANDBOX","").strip() not in {"","0"}:
        raise RuntimeError("Camera browser sandbox must remain enabled")
    if any(os.environ.get(key,"").strip() for key in (
        "QTWEBENGINE_REMOTE_DEBUGGING","QTWEBENGINEPROCESS_PATH","QTWEBENGINE_CHROMIUM_FLAGS",
    )):
        raise RuntimeError("Camera browser overrides are not admitted")
    if any(arg.startswith(("--no-sandbox","--disable-setuid-sandbox","--disable-web-security",
                           "--remote-debugging","--ignore-certificate-errors","--proxy-server",
                           "--host-resolver-rules")) for arg in sys.argv[1:]):
        raise RuntimeError("Unsafe camera browser argument refused")


def _make_browser(parent, policy):
    # Import the engine only after explicit admission; merely choosing a
    # camera or constructing a tile does not create a browser or request.
    from PySide6.QtWebEngineCore import (
        QWebEnginePage, QWebEngineProfile, QWebEngineSettings,
        QWebEngineUrlRequestInfo, QWebEngineUrlRequestInterceptor,
    )
    from PySide6.QtWebEngineWidgets import QWebEngineView

    class Interceptor(QWebEngineUrlRequestInterceptor):
        def __init__(self, profile):
            super().__init__(profile)
            self.retired=False

        def interceptRequest(self, info):
            kind=info.resourceType()
            types=QWebEngineUrlRequestInfo.ResourceType
            raw=info.requestUrl().toString(QUrl.ComponentFormattingOption.FullyEncoded)
            if self.retired:
                info.block(raw!="about:blank")
                return
            main=kind==types.ResourceTypeMainFrame
            frame=kind==types.ResourceTypeSubFrame
            local=kind in (types.ResourceTypeImage, types.ResourceTypeFontResource,
                           types.ResourceTypeMedia, types.ResourceTypeStylesheet)
            info.block(not policy.request_allowed(raw,main=main,frame=frame,local_resource=local))

    class Page(QWebEnginePage):
        def acceptNavigationRequest(self, url, kind, main):
            raw=url.toString(QUrl.ComponentFormattingOption.FullyEncoded)
            return (raw=="about:blank" or policy.exact_page(raw)) if main else policy.frame_allowed(raw)

        def createWindow(self, kind):
            return None

        def chooseFiles(self, mode, old, mime):
            return []

    view=QWebEngineView(parent)
    profile=QWebEngineProfile(QApplication.instance())
    # The profile has no persistent storage name. Keep it alive until its
    # page has actually been destroyed; never destroy a profile first.
    page=None
    try:
        if not profile.isOffTheRecord():
            raise RuntimeError("Private camera profile could not be established")
        profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        profile.setPushServiceEnabled(False)
        interceptor=Interceptor(profile)
        profile.setUrlRequestInterceptor(interceptor)
        profile.downloadRequested.connect(lambda download: download.cancel())
        page=Page(profile,view)
        page.destroyed.connect(lambda *_: QTimer.singleShot(0,profile.deleteLater))
        page.permissionRequested.connect(lambda permission: permission.deny())
        page.certificateError.connect(lambda error: error.rejectCertificate())
        settings=page.settings()
        for flag in (
            "JavascriptCanOpenWindows","LocalContentCanAccessFileUrls",
            "LocalContentCanAccessRemoteUrls","FullScreenSupportEnabled",
            "LocalStorageEnabled","ScreenCaptureEnabled","DnsPrefetchEnabled",
            "JavascriptCanAccessClipboard","JavascriptCanPaste",
        ):
            attribute=getattr(QWebEngineSettings.WebAttribute,flag,None)
            if attribute is not None:
                settings.setAttribute(attribute,False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture,True)
        # Preserve the provider's original layout, controls and notices. No
        # DOM/iframe rewrite, token access, custom scripts or raw-stream URL.
        settings.setUnknownUrlSchemePolicy(QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes)
        public_interfaces=getattr(QWebEngineSettings.WebAttribute,"WebRTCPublicInterfacesOnly",None)
        if public_interfaces is not None:
            settings.setAttribute(public_interfaces,True)
        view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        view.setPage(page)
        return view,page,profile,interceptor
    except BaseException:
        if page is None:
            profile.deleteLater()
        view.deleteLater()
        raise


class LinuxLiveCamera(QWidget):
    status_changed=Signal(str)
    LOAD_TIMEOUT_MS=30_000

    def __init__(self,item,parent=None):
        self.policy=CameraPolicy(item)
        super().__init__(parent)
        self.item=self.policy.item
        self._session=None
        self._closed=False
        self._active=False
        self._layout=QVBoxLayout(self)
        self._layout.setContentsMargins(0,0,0,0)
        self.message=QLabel("Live video · not connected")
        self.message.setWordWrap(True)
        self.message.setTextFormat(Qt.TextFormat.PlainText)
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._layout.addWidget(self.message)
        self.deadline=QTimer(self)
        self.deadline.setSingleShot(True)
        self.deadline.timeout.connect(lambda:self._fail("Camera page timed out; use Source"))

    @property
    def active(self):
        return self._active

    @property
    def closed(self):
        return self._closed

    def _status(self,text):
        self.message.setText(text)
        self.status_changed.emit(text)

    def start(self):
        if self._closed:
            return False
        if self._active:
            return True
        try:
            _session_guard()
            session=_make_browser(self,self.policy)
            self._session=session
            view,page,profile,interceptor=session
            self._active=True
            self._layout.addWidget(view,1)
            self.message.hide()
            view.loadFinished.connect(lambda ok,s=session:self._loaded(s,ok))
            page.renderProcessTerminated.connect(lambda *_,s=session:self._renderer_failed(s))
            self.deadline.start(self.LOAD_TIMEOUT_MS)
            self._status("Connecting original camera player · video not yet verified")
            view.setUrl(QUrl(self.policy.page))
            # Qt may deliver synchronous hide/stop callbacks during navigation.
            # Never report a successful start for a retired session.
            return self._active and not self._closed and self._session is session
        except (ImportError,OSError,RuntimeError,ValueError,AttributeError,TypeError):
            self._fail("Linux camera player unavailable; use Source")
            return False

    def _loaded(self,session,ok):
        if not self._active or self._session is not session:
            return
        if not ok:
            self._fail("Camera page unavailable; use Source or retry")
            return
        self.deadline.stop()
        self._status("Player page loaded · press Play if needed; video not verified")

    def _renderer_failed(self,session):
        if self._active and self._session is session:
            self._fail("Camera renderer stopped; use Source")

    def _fail(self,text):
        self.stop()
        self._status(text)

    def stop(self):
        active=self._active
        self._active=False
        self.deadline.stop()
        session,self._session=self._session,None
        if session:
            view,page,profile,interceptor=session
            # Deny all subsequent remote requests before stopping the page.
            interceptor.retired=True
            try:
                page.setAudioMuted(True)
                view.stop()
                view.setUrl(QUrl("about:blank"))
            finally:
                view.hide()
                self._layout.removeWidget(view)
                view.deleteLater()
        self.message.show()
        if active:
            self._status("Live camera stopped · private browser session retiring")

    def shutdown(self):
        self._closed=True
        self.stop()

    def hideEvent(self,event):
        self.stop()
        super().hideEvent(event)

    def closeEvent(self,event):
        self.shutdown()
        super().closeEvent(event)
