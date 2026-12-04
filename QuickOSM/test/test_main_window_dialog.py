"""Tests for the main window."""

import pytest

from qgis.PyQt.QtCore import Qt

from QuickOSM.definitions.gui import Panels
from QuickOSM.ui.dialog import Dialog


@pytest.fixture
def dialog(qtbot) -> Dialog:
    """The QuickOSM main dialog, closed and deleted by qtbot after the test."""
    dialog = Dialog()
    qtbot.addWidget(dialog)
    return dialog


def set_key_value(dialog: Dialog, row: int, key: str, value: str):
    """Select a key and a value in the given row of the key/value table."""
    table = dialog.table_keys_values_qq
    table.cellWidget(row, 1).setCurrentIndex(table.cellWidget(row, 1).findText(key))
    dialog.external_panels[Panels.QuickQuery].key_edited(row)
    table.cellWidget(row, 2).setCurrentIndex(table.cellWidget(row, 2).findText(value))


def show_query(qtbot, dialog: Dialog) -> str:
    """Click on 'Show query' and check that the query page is displayed."""
    qtbot.mouseClick(dialog.button_show_query, Qt.MouseButton.LeftButton)
    assert dialog.stacked_panels_widget.currentWidget() is dialog.query_page
    query = dialog.text_query.toPlainText()
    assert query != ''
    return query


def test_show_query_empty(qtbot, dialog):
    """Test we can show a query by switching tab with all params."""
    dialog.combo_query_type_qq.setCurrentIndex(dialog.combo_query_type_qq.findData('canvas'))
    show_query(qtbot, dialog)


@pytest.mark.parametrize(
    ('action', 'check'),
    [
        pytest.param(None, lambda query: True, id='default'),
        pytest.param('action_oql_qq', lambda query: query.endswith(';'), id='oql'),
        pytest.param('action_xml_qq', lambda query: query.rstrip().endswith('>'), id='xml'),
    ],
)
def test_show_query_key_value_in(qtbot, dialog, action, check):
    """Test we can show a query with key/value 'in' params, in each output format."""
    set_key_value(dialog, 0, 'amenity', 'bench')
    dialog.places_edits[Panels.QuickQuery].setText('foo')
    if action:
        getattr(dialog, action).trigger()
    assert check(show_query(qtbot, dialog))


def test_preset(dialog):
    """Test we can obtain a couple key/value with preset."""
    dialog.combo_preset_qq.setCurrentIndex(dialog.combo_preset_qq.findText('Shops/Food/Bakery'))
    dialog.external_panels[Panels.QuickQuery].choice_preset()
    table = dialog.table_keys_values_qq
    assert table.cellWidget(0, 1).currentText() == 'shop'
    assert table.cellWidget(0, 2).currentText() == 'bakery'


def test_add_row_below(qtbot, dialog):
    """Test we can add a row below in the table."""
    table = dialog.table_keys_values_qq
    set_key_value(dialog, 0, 'amenity', 'bench')
    qtbot.mouseClick(table.cellWidget(0, 3), Qt.MouseButton.LeftButton)
    set_key_value(dialog, 1, 'amenity', 'bar')
    qtbot.mouseClick(table.cellWidget(0, 3), Qt.MouseButton.LeftButton)

    assert table.rowCount() == 3
    # Not the value of the first row, it is cleared, see test_type_key_in_second_row
    assert table.cellWidget(0, 1).currentText() == 'amenity'
    assert table.cellWidget(1, 1).currentIndex() == 0
    assert (table.cellWidget(2, 1).currentText(), table.cellWidget(2, 2).currentText()) == ('amenity', 'bar')


def test_remove_row(qtbot, dialog):
    """Test we can remove a row in the table."""
    table = dialog.table_keys_values_qq
    set_key_value(dialog, 0, 'amenity', 'bench')
    qtbot.mouseClick(table.cellWidget(0, 3), Qt.MouseButton.LeftButton)
    set_key_value(dialog, 1, 'amenity', 'bar')
    qtbot.mouseClick(table.cellWidget(0, 4), Qt.MouseButton.LeftButton)

    assert table.rowCount() == 1
    assert (table.cellWidget(0, 1).currentText(), table.cellWidget(0, 2).currentText()) == ('amenity', 'bar')


@pytest.mark.xfail(reason='key_edited() uses the table selection, not the row of the edited key', strict=True)
def test_type_key_in_second_row(qtbot, dialog):
    """Typing a key in the second row must not clear the value of the first row."""
    table = dialog.table_keys_values_qq
    set_key_value(dialog, 0, 'amenity', 'bench')
    qtbot.mouseClick(table.cellWidget(0, 3), Qt.MouseButton.LeftButton)

    qtbot.keyClicks(table.cellWidget(1, 1).lineEdit(), 'shop')

    assert table.cellWidget(0, 2).currentText() == 'bench'
    assert table.cellWidget(1, 2).count() > 0
