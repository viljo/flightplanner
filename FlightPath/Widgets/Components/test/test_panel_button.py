from qgis.PyQt.QtTest import QSignalSpy
from FlightPath.Widgets.Components.PanelButtons import PanelButtons


def test_panel_buttons_should_have_save_and_cancel_buttons_by_default(qapp):
    buttons = PanelButtons()
    assert buttons.button_is_visible(PanelButtons.Buttons.ACCEPT)
    assert buttons.button_is_visible(PanelButtons.Buttons.CANCEL)
    assert not buttons.button_is_visible(PanelButtons.Buttons.REMOVE)


def test_cancel_button_hidden_when_only_accept_should_be_visible(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.ACCEPT)
    assert buttons.button_is_visible(PanelButtons.Buttons.ACCEPT)

    assert not buttons.button_is_visible(PanelButtons.Buttons.CANCEL)
    assert not buttons.button_is_visible(PanelButtons.Buttons.REMOVE)
    assert not buttons.remove_button.isVisible()
    assert not buttons.cancel_button.isVisible()


def test_cancel_signal_emitted_when_cancel_button_clicked(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.CANCEL)
    spy = QSignalSpy(buttons.cancelled)
    buttons.cancel_button.click()
    assert len(spy) == 1


def test_hidden_button_is_visible_after_reset(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.ACCEPT |
                           PanelButtons.Buttons.REMOVE)
    assert buttons.button_is_visible(PanelButtons.Buttons.REMOVE)
    buttons.set_buttons_visible(PanelButtons.Buttons.REMOVE, False)
    assert not buttons.button_is_visible(PanelButtons.Buttons.REMOVE)
    buttons.clear()
    assert buttons.button_is_visible(PanelButtons.Buttons.REMOVE)


def test_save_button_text_should_be_update_after_set_update_text(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.ACCEPT)
    assert buttons.save_button.text() == "Create"
    buttons.set_update_text()
    assert buttons.save_button.text() == "Update"
    buttons.clear()
    assert buttons.save_button.text() == "Create"
