"""Linux desktop notification adapter.

Use the existing Qt system tray and the desktop's notification service. No
subprocess, network request, new dependency or simulated Windows receipt.
Qt's showMessage is a void request: it never proves a banner was displayed.
The platform does not give this adapter per-message click identifiers, so a
notification click can reopen Pulse, but never selects an inferred event.
"""
from __future__ import annotations

from collections import deque
import html
import time
import unicodedata

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QSystemTrayIcon

from .security import event_id


OFF = "Linux desktop notifications off · alerts remain in Pulse history"
UNAVAILABLE = "Desktop notification service unavailable · alerts remain in Pulse history"
READY = "Linux desktop notifications enabled · visibility depends on the desktop"
REQUESTED = "Requested Linux desktop notification; visibility unconfirmed"
UNKNOWN = "Desktop notification request outcome unknown; retained in history"
SUPPRESSED = "Native notification suppressed by current monitoring/quiet/mute settings"
THROTTLED = "Desktop notification rate limited; retained in history"


def _plain(value, maximum):
    """Bound untrusted report fields and prevent markup/control injection."""
    value = str(value or "")[:maximum]
    value = "".join(" " if unicodedata.category(ch).startswith("C") else ch for ch in value)
    return html.escape(" ".join(value.split()), quote=False)


class LinuxNotifications(QObject):
    activated = Signal(str)
    status_changed = Signal(str)
    delivery_changed = Signal(str, str)

    def __init__(self, *, enabled=True, predicate=None, parent=None, clock=None):
        super().__init__(parent)
        self.enabled = bool(enabled)
        self.predicate = predicate or (lambda: True)
        self._clock = clock or time.monotonic
        self._tray = None
        self._requested = False
        self._closing = False
        self._seen = deque(maxlen=512)
        self._last_submission = None
        self.status = OFF

    def attach_tray(self, tray):
        if self._tray is tray:
            return
        if self._tray is not None or self._closing:
            raise RuntimeError("Linux notification tray already attached or closed")
        self._tray = tray
        tray.messageClicked.connect(self._clicked)

    def _available(self):
        try:
            return (self._tray is not None and self._tray.isSystemTrayAvailable()
                    and self._tray.isVisible() and self._tray.supportsMessages())
        except (AttributeError, RuntimeError):
            return False

    def _status(self, value):
        if value != self.status:
            self.status = value
            self.status_changed.emit(value)

    def start(self):
        if self._closing:
            return
        self._requested = self.enabled
        if not self._requested:
            self._status(OFF)
            return
        self._status(READY if self._available() else UNAVAILABLE)

    @Slot(dict, str)
    def notify(self, event, reason):
        if not isinstance(event, dict) or not isinstance(event.get("id"), str):
            raise ValueError("Invalid notification event")
        identifier = event_id(event["id"])
        raw_alert_id = event.get("_alert_id", identifier)
        if not isinstance(raw_alert_id, str):
            raise ValueError("Invalid alert identifier")
        alert_id = event_id(raw_alert_id)
        if alert_id in self._seen:
            return False
        self._seen.append(alert_id)
        if self._closing or not self.enabled or not self._requested:
            self.delivery_changed.emit(alert_id, OFF)
            return False
        if not self.predicate():
            self.delivery_changed.emit(alert_id, SUPPRESSED)
            return False
        if not self._available():
            self._status(UNAVAILABLE)
            self.delivery_changed.emit(alert_id, UNAVAILABLE)
            return False
        self._status(READY)
        now = self._clock()
        if self._last_submission is not None and now - self._last_submission < 5:
            self.delivery_changed.emit(alert_id, THROTTLED)
            return False
        title = _plain(event.get("title") or "Global Pulse update", 150)
        details = " · ".join(_plain(value, limit) for value, limit in (
            (event.get("region") or "Global", 80),
            (event.get("severity") or "unassessed", 30),
            (event.get("verification") or "unverified", 40),
        ))
        body = details + " · " + _plain(reason, 220)
        # Recheck preference after formatting; no delayed queue or blind retry.
        if not self._requested or self._closing or not self.predicate():
            self.delivery_changed.emit(alert_id, SUPPRESSED)
            return False
        self._last_submission = now
        try:
            self._tray.showMessage(title, body, QSystemTrayIcon.MessageIcon.Information, 5000)
        except (RuntimeError, OSError):
            self.delivery_changed.emit(alert_id, UNKNOWN)
            return False
        self.delivery_changed.emit(alert_id, REQUESTED)
        return True

    @Slot()
    def _clicked(self):
        # Qt does not identify which notification was clicked. Never navigate
        # to the latest or most recently submitted event by guessing.
        if not self._closing and self.enabled and self._requested and self.predicate():
            self.activated.emit("")

    def disable_nonblocking(self):
        self._requested = False
        self._status(OFF)

    def begin_close(self):
        self._closing = True
        self._requested = False
        # No child process, queue or correlated desktop acknowledgement.
        # Already-submitted notifications may remain in the desktop history.
        return []

    def close_ready(self):
        return True

    def stop(self):
        self.begin_close()
