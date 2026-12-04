"""Tests for the layer actions, checking the messages pushed in the message bar."""

import pytest

from qgis.core import Qgis

from QuickOSM.core.actions import Actions


@pytest.fixture
def message_bar(qgis_iface):
    """The message bar of the stubbed iface, emptied before the test."""
    message_bar = qgis_iface.messageBar()
    message_bar.clear_messages()
    return message_bar


def test_run_empty_value(message_bar):
    """An empty field value warns the user, without opening anything."""
    Actions.run('website', '')
    assert message_bar.get_messages(Qgis.MessageLevel.Warning) == [
        "no-title:Sorry, the field 'website' is empty for this entity."
    ]
    assert message_bar.get_messages(Qgis.MessageLevel.Critical) == []


@pytest.mark.parametrize(('network', 'ref'), [('', '42'), ('TCL', ''), ('', '')])
def test_run_sketch_line_empty(message_bar, network, ref):
    """A missing network or ref warns the user."""
    Actions.run_sketch_line(network, ref)
    assert len(message_bar.get_messages(Qgis.MessageLevel.Warning)) == 1


def test_run_josm_disabled(message_bar, monkeypatch):
    """If JOSM remote control does not answer, a critical message is displayed."""
    monkeypatch.setattr('QuickOSM.core.actions.open_object', lambda value: False)
    Actions.run('josm', 'n123')
    assert message_bar.get_messages(Qgis.MessageLevel.Critical) == [
        'no-title:The JOSM remote seems to be disabled.'
    ]


def test_run_website_opens_url(message_bar, monkeypatch):
    """A website field opens the URL, without any message."""
    opened = []
    monkeypatch.setattr('QuickOSM.core.actions.open_webpage', opened.append)
    Actions.run('website', 'https://www.openstreetmap.org')
    assert opened == ['https://www.openstreetmap.org']
    assert message_bar.get_messages(Qgis.MessageLevel.Warning) == []
