import enum

from gi.repository import Gtk

from editor import values
from common.model import ActivationOperator

from . import variable_chooser_dialog

class StepActivationView(Gtk.Box):
    class Type(enum.Enum):
        BOOL = enum.auto()
        INT = enum.auto()
        FLOAT = enum.auto()

    class PauseEditability():
        def __init__(self, step_activation_view):
            self.step_activation_view = step_activation_view

        def __enter__(self):
            self.editable = self.step_activation_view.editable
            self.step_activation_view.editable = False

        def __exit__(self, exc_type, exc_value, traceback):
            self.step_activation_view.editable = self.editable

    def __init__(self, graph_view):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL)
        self.props.margin = 8
        self.props.spacing = 8

        self.graph_view = graph_view

        self.current_graph = None
        self.current_type = StepActivationView.Type.INT


        self.operator_model = Gtk.ListStore(str)
        self.operator_model.append(["="])
        self.operator_model.append(["!="])
        self.operator_model.append(["<"])
        self.operator_model.append([">"])
        self.operator_model.append(["<="])
        self.operator_model.append([">="])

        self.bool_operator_model = Gtk.ListStore(str)
        self.bool_operator_model.append(["is True"])
        self.bool_operator_model.append(["is False"])

        self.float_adjustment = Gtk.Adjustment.new(0.0, -1e300, 1e300, 0.01, 0.01, 0.0)
        self.float_digits = 4
        self.int_adjustment = Gtk.Adjustment.new(0.0, -1e300, 1e300, 1, 1, 0.0)
        self.int_digits = 0



        self.variable_activation_checkbutton = Gtk.CheckButton.new_with_label("Activate only if ")
        self.activation_variable_button = Gtk.Button.new_with_label("select...")

        self.operator_dropdown = Gtk.ComboBox.new_with_model(self.operator_model)
        renderer_operator = Gtk.CellRendererText()
        self.operator_dropdown.pack_start(renderer_operator, True)
        self.operator_dropdown.add_attribute(renderer_operator, "text", 0)

        self.comparison_value_spin_button = Gtk.SpinButton()
        self.comparison_value_spin_button.set_adjustment(self.int_adjustment)
        self.comparison_value_spin_button.set_digits(self.int_digits)


        self.pack_start(self.variable_activation_checkbutton, True, True, 0)
        self.pack_start(self.activation_variable_button, True, True, 0)
        self.pack_start(self.operator_dropdown, True, True, 0)
        self.pack_end(self.comparison_value_spin_button, True, True, 0)

        self.variable_activation_checkbutton.connect("toggled", self.callback_conditional_activation_toggled)
        self.activation_variable_button.connect("clicked", self.select_activation_variable)
        self.operator_dropdown.connect("changed", self.callback_operator_changed)
        self.comparison_value_spin_button.connect("value-changed", self.callback_comparison_value_changed)

    def pause_editability(self):
        return StepActivationView.PauseEditability(self)


    def set_operator(self, operator, send_signal=True):
        if operator is None or operator >= len(self.operator_dropdown.get_model()):
            # if no preference or an invalid preference is given, default to "=" or "is True"
            operator = 0

        if send_signal:
            self.operator_dropdown.set_active(operator)

        if self.current_graph and self.editable:
            self.current_graph.set_activation_operator(ActivationOperator(operator))

    def set_value(self, value, send_signal=True):
        if isinstance(value, float) and self.current_type != StepActivationView.Type.FLOAT:
            value = int(value)
        if value is None:
            value = 0

        if send_signal:
            self.comparison_value_spin_button.set_value(value)

        if self.current_graph and self.editable:
            self.current_graph.set_comparison_value(value)

    def set_type(self, ty, preferred_op=None, preferred_value=None):
        if ty is None:
            self.operator_dropdown.set_model(self.bool_operator_model)
            self.operator_dropdown.set_sensitive(False)
            self.comparison_value_spin_button.set_sensitive(False)
            self.comparison_value_spin_button.set_adjustment(self.int_adjustment)
            self.comparison_value_spin_button.set_digits(self.int_digits)
            self.comparison_value_spin_button.set_value(0)
            ty = StepActivationView.Type.INT
        elif ty == StepActivationView.Type.BOOL:
            self.operator_dropdown.set_model(self.bool_operator_model)
            self.operator_dropdown.set_sensitive(True)
            self.comparison_value_spin_button.set_sensitive(False)
            self.comparison_value_spin_button.set_adjustment(self.int_adjustment)
            self.comparison_value_spin_button.set_digits(self.int_digits)
            self.comparison_value_spin_button.set_value(0)
        elif ty == StepActivationView.Type.INT:
            self.operator_dropdown.set_model(self.operator_model)
            self.operator_dropdown.set_sensitive(True)
            self.comparison_value_spin_button.set_sensitive(True)
            self.comparison_value_spin_button.set_adjustment(self.int_adjustment)
            self.comparison_value_spin_button.set_digits(self.int_digits)
        elif ty == StepActivationView.Type.FLOAT:
            self.operator_dropdown.set_model(self.operator_model)
            self.operator_dropdown.set_sensitive(True)
            self.comparison_value_spin_button.set_sensitive(True)
            self.comparison_value_spin_button.set_adjustment(self.float_adjustment)
            self.comparison_value_spin_button.set_digits(self.float_digits)

        self.current_type = ty
        self.set_operator(preferred_op)
        self.set_value(preferred_value)

    def set_variable(self, variable, preferred_op=None, preferred_value=None):
        if variable is None:
            self.variable_activation_checkbutton.set_active(False)
            self.activation_variable_button.set_label("select...")
            self.set_type(None)
        else:
            self.activation_variable_button.set_label(variable.name.value)

            if variable.datatype.type_id == values.Boolean.type_id:
                self.set_type(StepActivationView.Type.BOOL, preferred_op, preferred_value)
            elif variable.datatype.type_id == values.Integer.type_id:
                self.set_type(StepActivationView.Type.INT, preferred_op, preferred_value)
            elif variable.datatype.type_id == values.Float.type_id:
                self.set_type(StepActivationView.Type.FLOAT, preferred_op, preferred_value)
            else:
                print("unsupported datatype for activation variable")
                self.set_type(None)

        if self.current_graph and self.editable:
            self.current_graph.set_activation_variable(variable)

    def show_variable_chooser(self, old_variable):
        variable_reference = values.VariableReference(old_variable)

        variable_chooser_dialog.create_variable_chooser_dialog(
            variable_reference,
            self.graph_view.editor_ui,
            self.graph_view.editor_ui.window
        )
        
        return variable_reference.value


    def set_current_graph(self, graph, is_editable):
        self.current_graph = graph
        self.editable = False

        if self.current_graph:
            self.variable_activation_checkbutton.set_active(self.current_graph.activation_variable.value is not None)
            self.set_variable(self.current_graph.activation_variable.value, self.current_graph.activation_operator, self.current_graph.comparison_value)
            self.set_sensitive(is_editable)
        else:
            self.variable_activation_checkbutton.set_active(False)
            self.set_variable(None)
            self.set_sensitive(False)

        self.editable = is_editable

    def callback_conditional_activation_toggled(self, toggle_button):
        if toggle_button.get_active():
            if self.current_graph.activation_variable.value is None:
                self.select_activation_variable(None)
            else:
                with self.pause_editability():
                    self.set_variable(self.current_graph.activation_variable.value, self.current_graph.activation_operator, self.current_graph.comparison_value)
        else:
            self.set_variable(None)
            
        return False

    def select_activation_variable(self, _button):
        if self.current_graph:
            old_variable = self.current_graph.activation_variable.value

            new_variable = self.show_variable_chooser(old_variable)

            if new_variable is not None and new_variable.length != 1:
                print("Activation variables must have length 1")
                new_variable = old_variable
            if new_variable is not None and new_variable.datatype.type_id not in [values.Boolean.type_id, values.Integer.type_id, values.Float.type_id]:
                print("Activation variables must be of type Boolean, Integer or Float")
                new_variable = old_variable

            self.set_variable(new_variable, self.current_graph.activation_operator, self.current_graph.comparison_value)

        return False

    def callback_operator_changed(self, combo):
        operator = combo.get_active()
        self.set_operator(operator, send_signal=False)
        return False

    def callback_comparison_value_changed(self, spin_button):
        value = spin_button.get_value()
        self.set_value(value, send_signal=False)
        return False
