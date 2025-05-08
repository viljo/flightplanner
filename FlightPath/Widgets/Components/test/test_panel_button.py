from qgis.PyQt.QtTest import QSignalSpy
from FlightPath.Widgets.Components.PanelButtons import PanelButtons


def test_panel_buttons_should_have_save_and_cancel_buttons_by_default(qapp):
    buttons = PanelButtons()
    assert buttons.button_is_visible(PanelButtons.Buttons.ACCEPT)
    assert buttons.button_is_visible(PanelButtons.Buttons.CANCEL)
    assert not buttons.button_is_visible(PanelButtons.Buttons.REMOVE)
    assert not buttons.button_is_visible(PanelButtons.Buttons.APPLY)


def test_cancel_button_hidden_when_only_accept_should_be_visible(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.ACCEPT)
    assert buttons.button_is_visible(PanelButtons.Buttons.ACCEPT)

    assert not buttons.button_is_visible(PanelButtons.Buttons.CANCEL)
    assert not buttons.button_is_visible(PanelButtons.Buttons.REMOVE)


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


def test_apply_button_should_not_be_visible_by_default(qapp):
    buttons = PanelButtons()
    assert not buttons.button_is_visible(PanelButtons.Buttons.APPLY)


def test_apply_button_visible_when_specified(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.APPLY)
    assert buttons.button_is_visible(PanelButtons.Buttons.APPLY)


def test_apply_signal_emitted_when_apply_button_clicked(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.APPLY)
    spy = QSignalSpy(buttons.applied)
    buttons.apply_button.click()
    assert len(spy) == 1


def test_reset_button_visibility_can_be_toggled(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.RESET)
    assert buttons.button_is_visible(PanelButtons.Buttons.RESET)
    buttons.set_buttons_visible(PanelButtons.Buttons.RESET, False)
    assert not buttons.button_is_visible(PanelButtons.Buttons.RESET)
    buttons.set_buttons_visible(PanelButtons.Buttons.RESET, True)
    assert buttons.button_is_visible(PanelButtons.Buttons.RESET)


def test_reset_button_should_not_be_visible_by_default(qapp):
    buttons = PanelButtons()
    assert not buttons.button_is_visible(PanelButtons.Buttons.RESET)


def teset_reset_button_visible_when_specified(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.RESET)
    assert buttons.button_is_visible(PanelButtons.Buttons.RESET)


def teset_reset_signal_emitted_when_apply_button_clicked(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.RESET)
    spy = QSignalSpy(buttons.applied)
    buttons.apply_button.click()
    assert len(spy) == 1


def teset_reset_button_visibility_can_be_toggled(qapp):
    buttons = PanelButtons(PanelButtons.Buttons.RESET)
    assert buttons.button_is_visible(PanelButtons.Buttons.RESET)
    buttons.set_buttons_visible(PanelButtons.Buttons.RESET, False)
    assert not buttons.button_is_visible(PanelButtons.Buttons.RESET)
    buttons.set_buttons_visible(PanelButtons.Buttons.RESET, True)
    assert buttons.button_is_visible(PanelButtons.Buttons.RESET)
