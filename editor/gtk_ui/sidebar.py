from gi.repository import Gtk

from . import gtk_iwidgets

def callback(mutable, new_value):
    mutable.value = new_value

class Sidebar(Gtk.ScrolledWindow):
    def __init__(self, graph_view):
        super().__init__(hadjustment=None, vadjustment=None)
        self.graph_view = graph_view

        self.viewbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(self.viewbox)

        self.viewbox.set_spacing(0)
        self.viewbox.set_size_request(200, -1)
        self.show_all()

    def update_inputs(self):
        for child in self.viewbox.get_children():
            self.viewbox.remove(child)
        
        is_first = True
        for node in self.graph_view.graph.selected_nodes:

            box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
            
            input_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 4)
            input_expander = Gtk.Expander.new("Inputs")
            input_expander.props.margin = 4
            input_expander.set_expanded(True)
            input_expander.add(input_box)

            for input in node.inputs:
                iwidget_type = gtk_iwidgets.datatype_iwidget_mapping[input.value.__class__]
                iwidget = iwidget_type(input, self)
                input_box.add(iwidget.get_gtk_widget())


            node_name_label = Gtk.Label(label=node.title.value)

            if not is_first:
                box.pack_start(Gtk.Separator(), False, False, 4)
            box.pack_start(node_name_label, False, False, 4)
            box.pack_start(input_expander, False, False, 0)

            self.viewbox.pack_start(box, False, False, 0)
            is_first = False

        self.show_all()
