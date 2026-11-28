"""Deterministic Linux adapter contract; fake tray does not prove desktop delivery."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from global_pulse.linux_notifications import (
    LinuxNotifications, OFF, READY, REQUESTED, SUPPRESSED, THROTTLED, UNAVAILABLE, UNKNOWN,
)


class FakeTray(QObject):
    messageClicked = Signal()
    def __init__(self):
        super().__init__()
        self.available = self.visible = self.messages = True
        self.fail = False
        self.calls = []

    def isSystemTrayAvailable(self):
        return self.available

    def isVisible(self):
        return self.visible

    def supportsMessages(self):
        return self.messages

    def showMessage(self, *args):
        self.calls.append(args)
        if self.fail:
            raise RuntimeError("desktop unavailable")


def report(identifier="alert-a", title="Global event"):
    return {"id": "event-a", "_alert_id": identifier, "title": title,
            "region": "Europe", "severity": "high", "verification": "developing"}


@pytest.fixture
def harness():
    app = QApplication.instance() or QApplication([])
    state = {"time": 100.0, "allow": True}
    tray = FakeTray()
    bridge = LinuxNotifications(predicate=lambda: state["allow"], clock=lambda: state["time"])
    bridge.attach_tray(tray)
    receipts, activations = [], []
    bridge.delivery_changed.connect(lambda *row: receipts.append(row))
    bridge.activated.connect(activations.append)
    yield bridge, tray, state, receipts, activations
    bridge.stop()


def test_default_off_and_demo_never_send(harness):
    bridge, tray, state, receipts, _ = harness
    assert not bridge.notify(report(), "Update")
    assert receipts == [("alert-a", OFF)] and not tray.calls
    demo = LinuxNotifications(enabled=False)
    demo.attach_tray(tray)
    demo.start()
    assert not demo.notify(report("demo"), "Update")
    assert not tray.calls


def test_opt_in_requests_exact_receipt_not_visible_delivery(harness):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    assert bridge.status == READY
    assert bridge.notify(report(), "Update")
    assert receipts == [("alert-a", REQUESTED)]
    assert len(tray.calls) == 1
    assert "Global event" == tray.calls[0][0]
    assert "visibility unconfirmed" in receipts[0][1]


def test_duplicate_and_rate_limited_never_blindly_replayed(harness):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    assert bridge.notify(report("first"), "Update")
    assert not bridge.notify(report("first"), "Duplicate")
    assert not bridge.notify(report("second"), "Rate limit")
    assert receipts[-1] == ("second", THROTTLED)
    state["time"] += 6
    assert not bridge.notify(report("second"), "No retry")
    assert bridge.notify(report("third"), "New event")
    assert len(tray.calls) == 2


@pytest.mark.parametrize("attribute", ["available", "visible", "messages"])
def test_no_supported_tray_keeps_history(harness, attribute):
    bridge, tray, state, receipts, _ = harness
    setattr(tray, attribute, False)
    bridge.start()
    assert bridge.status == UNAVAILABLE
    assert not bridge.notify(report(), "Update")
    assert receipts[-1] == ("alert-a", UNAVAILABLE)
    assert not tray.calls
    setattr(tray, attribute, True)
    assert bridge.notify(report("next"), "New update")
    assert bridge.status == READY


def test_quiet_mute_pause_predicate_checked(harness):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    state["allow"] = False
    assert not bridge.notify(report(), "Quiet")
    assert receipts[-1] == ("alert-a", SUPPRESSED)
    assert not tray.calls


def test_opt_out_and_reenable(harness):
    bridge, tray, state, receipts, activations = harness
    bridge.start()
    assert bridge.notify(report(), "Update")
    bridge.disable_nonblocking()
    assert bridge.status == OFF
    tray.messageClicked.emit()
    assert activations == []
    state["time"] += 6
    assert not bridge.notify(report("off"), "Update")
    bridge.start()
    assert bridge.notify(report("on"), "Update")
    assert len(tray.calls) == 2


def test_click_never_guesses_event_identity(harness):
    bridge, tray, state, receipts, activations = harness
    bridge.start()
    bridge.notify(report(), "Update")
    tray.messageClicked.emit()
    assert activations == [""]
    bridge.begin_close()
    tray.messageClicked.emit()
    bridge.start()
    assert not bridge.notify(report("after-close"), "Update")
    assert activations == [""] and bridge.close_ready()


def test_unknown_submission_is_not_retried(harness):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    tray.fail = True
    assert not bridge.notify(report(), "Update")
    assert receipts[-1] == ("alert-a", UNKNOWN)
    tray.fail = False
    state["time"] += 6
    assert not bridge.notify(report(), "No retry")
    assert len(tray.calls) == 1


def test_markup_controls_and_lengths_bounded(harness):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    assert bridge.notify(report(title="<b>A</b>\n\x00"+"x"*1000), "<img src=x>"+"z"*1000)
    title, body, *_ = tray.calls[0]
    assert "<" not in title and "<" not in body
    assert "\x00" not in title and "\n" not in title
    assert len(title)<800 and len(body)<2000


@pytest.mark.parametrize("event", [{"id":"../bad"}, {"id":"safe", "_alert_id":None}, {"id":None}])
def test_bad_identity_rejected(harness, event):
    bridge, tray, state, receipts, _ = harness
    bridge.start()
    with pytest.raises(ValueError):
        bridge.notify(event,"Update")
    assert not tray.calls and not receipts
