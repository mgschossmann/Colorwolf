from gi.repository import Gtk

from editor import values

from . import variable_chooser_dialog

from .live_gtk_color_chooser.color_chooser_gtk_widget import ColorChooserGtkWidget


class BaseGtkIwidget():
    def __init__(self, node_input, sidebar):
        self.node_input = node_input
        self.title = node_input.title
        self.enabled = not node_input.connected
        self.sidebar = sidebar

    def get_gtk_widget(self):
        raise NotImplementedError()

class NumberGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar, value_constructor, num_digits, step_size, cast_to_int):
        super().__init__(node_input, sidebar)

        self.value_constructor = value_constructor
        self.num_digits = num_digits
        self.step_size = step_size
        self.cast_to_int = cast_to_int

        self.label = Gtk.Label(self.title.value)

        self.spin_button = Gtk.SpinButton()
        self.spin_button.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, self.step_size, self.step_size, 0.0))
        self.spin_button.set_digits(self.num_digits)

        self.widget = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        self.widget.add(self.label)
        self.widget.add(self.spin_button)

        if self.enabled:
            self.spin_button.set_value(self.node_input.value.value)
        else:
            self.spin_button.set_sensitive(False)
        
        self.spin_button.connect("value-changed", self.spin_callback)

    def spin_callback(self, spin_button):
        if self.cast_to_int:
            self.node_input.set_static_value(self.value_constructor(int(spin_button.get_value())))
        else:
            self.node_input.set_static_value(self.value_constructor(spin_button.get_value()))

    def get_gtk_widget(self):
        return self.widget


class IntegerGtkIwidget(NumberGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar, values.Integer, 0, 1, True)


class FloatGtkIwidget(NumberGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar, values.Float, 4, 0.01, False)


class ColorChooserGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        
        self.label = Gtk.Label(self.title.value)

        self.color_chooser = ColorChooserGtkWidget()
        self.color_chooser.get_model().set_callback(self.color_chooser_callback)

        self.widget = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        self.widget.add(self.label)
        self.widget.add(self.color_chooser)

        if self.enabled:
            model = self.color_chooser.get_model()
            value = self.node_input.value
            model.set_rgb(red=value.red, green=value.green, blue=value.blue)
        else:
            self.widget.set_sensitive(False)
            model = self.color_chooser.get_model()
            model.set_rgb(red=1.0, green=1.0, blue=1.0)
            model.set_sensitivity(False)
        
    def color_chooser_callback(self, model):
        self.node_input.set_static_value(values.RGBColor(model.red, model.green, model.blue))

    def get_gtk_widget(self):
        return self.widget


class BooleanGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        self.check_button = Gtk.CheckButton.new_with_label(self.title.value)
        self.button = Gtk.Button.new_with_label("Negate")
        self.widget = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 0)
        self.widget.add(self.check_button)
        self.widget.add(self.button)
        self.inverted = False

        if self.enabled:
            self.check_button.set_active(self.node_input.value.value)
        else:
            self.check_button.set_sensitive(False)
            self.button.set_sensitive(False)
        
        self.check_button.connect("toggled", self.check_button_toggled)
        self.button.connect("button-press-event", self.button_press_callback)
        self.button.connect("button-release-event", self.button_release_callback)

    def get_gtk_widget(self):
        return self.widget

    def check_button_toggled(self, toggle_button):
        self._update_value()
        return False

    def button_press_callback(self, button, event):
        if event.get_click_count()[1] != 1:
            return False
        self.inverted = True
        self._update_value(temporary=True)
        return False

    def button_release_callback(self, button, event):
        self.inverted = False
        self._update_value(temporary=True)
        return False

    def _update_value(self, temporary=False):
        value = self.check_button.get_active()
        if self.inverted:
            value = not value
        self.node_input.set_static_value(values.Boolean(value), temporary)


class EmptyGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        self.label = Gtk.Label(self.title.value)
        self.widget = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 0)
        self.widget.add(self.label)

    def get_gtk_widget(self):
        return self.widget


class VariableReferenceGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)

        self.label = Gtk.Label(self.title.value)

        self.button = Gtk.Button()

        self.widget = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        self.widget.add(self.label)
        self.widget.add(self.button)

        if self.enabled:
            self.button.set_label(self._label_from_value())
        else:
            self.button.set_label("None")
            self.button.set_sensitive(False)
        
        self.button.connect("clicked", self.button_callback)

    def button_callback(self, spin_button):
        old_value = self.node_input.value.value
        variable_reference = values.VariableReference(old_value)
        variable_chooser_dialog.create_variable_chooser_dialog(
            variable_reference,
            self.sidebar.graph_view.editor_ui,
            self.sidebar.graph_view.editor_ui.window
        )
        if variable_reference.value != old_value:
            self.node_input.set_static_value(values.VariableReference(variable_reference.value))
            self.button.set_label(self._label_from_value())

    def _label_from_value(self):
        if self.node_input.value.value is None:
            return "None"
        else:
            return self.node_input.value.value.name.value

    def get_gtk_widget(self):
        return self.widget


class EventGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        self.widget = Gtk.Button.new_with_label(self.title.value)

        if not self.enabled:
            self.widget.set_sensitive(False)
        
        self.widget.connect("button-press-event", self.button_press_callback)

    def get_gtk_widget(self):
        return self.widget

    def button_press_callback(self, button, event):
        if event.get_click_count()[1] != 1:
            return
        self.node_input.increment_event_counter(self.sidebar.graph_view.graph_instance)

class Vector2dGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        
        self.label = Gtk.Label(self.title.value)

        self.spin_button_x = Gtk.SpinButton()
        self.spin_button_x.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0))
        self.spin_button_x.set_digits(4)

        self.spin_button_y = Gtk.SpinButton()
        self.spin_button_y.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0))
        self.spin_button_y.set_digits(4)

        self.widget = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        self.widget.add(self.label)
        self.widget.add(self.spin_button_x)
        self.widget.add(self.spin_button_y)

        if self.enabled:
            value = self.node_input.value
            self.spin_button_x.set_value(value.x)
            self.spin_button_y.set_value(value.y)
        else:
            self.spin_button_x.set_sensitive(False)
            self.spin_button_y.set_sensitive(False)
        
        self.spin_button_x.connect("value-changed", self.spin_callback_x)
        self.spin_button_y.connect("value-changed", self.spin_callback_y)
        
    def spin_callback_x(self, spin_button):
        value = self.node_input.value
        self.node_input.set_static_value(values.Vector2d(spin_button.get_value(), value.y))

    def spin_callback_y(self, spin_button):
        value = self.node_input.value
        self.node_input.set_static_value(values.Vector2d(value.x, spin_button.get_value()))

    def get_gtk_widget(self):
        return self.widget


class Vector3dGtkIwidget(BaseGtkIwidget):
    def __init__(self, node_input, sidebar):
        super().__init__(node_input, sidebar)
        
        self.label = Gtk.Label(self.title.value)

        self.spin_button_x = Gtk.SpinButton()
        self.spin_button_x.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0))
        self.spin_button_x.set_digits(4)

        self.spin_button_y = Gtk.SpinButton()
        self.spin_button_y.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0))
        self.spin_button_y.set_digits(4)

        self.spin_button_z = Gtk.SpinButton()
        self.spin_button_z.set_adjustment(Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0))
        self.spin_button_z.set_digits(4)

        self.widget = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        self.widget.add(self.label)
        self.widget.add(self.spin_button_x)
        self.widget.add(self.spin_button_y)
        self.widget.add(self.spin_button_z)

        if self.enabled:
            value = self.node_input.value
            self.spin_button_x.set_value(value.x)
            self.spin_button_y.set_value(value.y)
            self.spin_button_z.set_value(value.z)
        else:
            self.spin_button_x.set_sensitive(False)
            self.spin_button_y.set_sensitive(False)
            self.spin_button_z.set_sensitive(False)
        
        self.spin_button_x.connect("value-changed", self.spin_callback_x)
        self.spin_button_y.connect("value-changed", self.spin_callback_y)
        self.spin_button_z.connect("value-changed", self.spin_callback_z)
        
    def spin_callback_x(self, spin_button):
        value = self.node_input.value
        self.node_input.set_static_value(values.Vector3d(spin_button.get_value(), value.y, value.z))

    def spin_callback_y(self, spin_button):
        value = self.node_input.value
        self.node_input.set_static_value(values.Vector3d(value.x, spin_button.get_value(), value.z))
#
    def spin_callback_z(self, spin_button):
        value = self.node_input.value
        self.node_input.set_static_value(values.Vector3d(value.x, value.y, spin_button.get_value()))

    def get_gtk_widget(self):
        return self.widget



datatype_iwidget_mapping = {
    values.Integer: IntegerGtkIwidget,
    values.Float: FloatGtkIwidget,
    values.Boolean: BooleanGtkIwidget,
    values.VariableReference: VariableReferenceGtkIwidget,
    values.RGBColor: ColorChooserGtkIwidget,
    values.Empty: EmptyGtkIwidget,
    values.Event: EventGtkIwidget,
    values.Vector2d: Vector2dGtkIwidget,
    values.Vector3d: Vector3dGtkIwidget
}
