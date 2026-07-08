from gi.repository import Gtk

class GenericTreeEditor(Gtk.Box):
    def __init__(self, model):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)

        self.model = model
        self.tree_view = Gtk.TreeView(model=self.model, reorderable=True)
        self.tree_view.set_search_column(-1)

        self.selection = self.tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)
        
        buttons_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        buttons_box.props.margin = 8
        buttons_box.props.spacing = 8
        
        button_add = Gtk.Button.new_from_icon_name("gtk-add", Gtk.IconSize.BUTTON)
        button_remove = Gtk.Button.new_from_icon_name("gtk-remove", Gtk.IconSize.BUTTON)
        button_up = Gtk.Button.new_from_icon_name("gtk-go-up", Gtk.IconSize.BUTTON)
        button_down = Gtk.Button.new_from_icon_name("gtk-go-down", Gtk.IconSize.BUTTON)
        button_duplicate = Gtk.Button.new_from_icon_name("gtk-copy", Gtk.IconSize.BUTTON)

        buttons_box.pack_start(button_add, True, True, 0)
        buttons_box.pack_start(button_remove, True, True, 0)
        buttons_box.pack_start(button_down, True, True, 0)
        buttons_box.pack_start(button_up, True, True, 0)
        buttons_box.pack_start(button_duplicate, True, True, 0)

        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(self.tree_view)

        self.pack_start(scrolled_tree_view, True, True, 0)
        self.pack_end(buttons_box, False, True, 0)

        button_add.connect("clicked", self.callback_button_add)
        button_remove.connect("clicked", self.callback_button_remove)
        button_down.connect("clicked", self.callback_button_down)
        button_up.connect("clicked", self.callback_button_up)
        button_duplicate.connect("clicked", self.callback_button_duplicate)


    def add_text_column(self, title, src_column_index, edit_callback, *, properties={}):
        def callback(renderer, path, new_text):
            iter = self.model.get_iter_from_string(path)
            edit_callback(iter, new_text)

        renderer = Gtk.CellRendererText(editable=True)
        renderer.connect("edited", callback)
        column = Gtk.TreeViewColumn(title, renderer, text=src_column_index)
        for prop in properties:
            column.set_property(prop, properties[prop])
        self.tree_view.append_column(column)

    def add_boolean_column(self, title, src_column_index, toggle_callback, *, properties={}, radio=False):
        def callback(renderer, path):
            iter = self.model.get_iter_from_string(path)
            toggle_callback(iter)

        renderer = Gtk.CellRendererToggle(activatable=True, radio=(1 if radio else 0))
        renderer.connect("toggled", callback)
        column = Gtk.TreeViewColumn(title, renderer, active=src_column_index)
        for prop in properties:
            column.set_property(prop, properties[prop])
        self.tree_view.append_column(column)

    def add_icon_column(self, title, src_column_index, *, properties={}):
        renderer = Gtk.CellRendererPixbuf()
        column = Gtk.TreeViewColumn(title, renderer, icon_name=src_column_index)
        for prop in properties:
            column.set_property(prop, properties[prop])
        self.tree_view.append_column(column)


    def callback_button_add(self, button):
        model, iter = self.selection.get_selected()
        model.add_new_element_after(iter)

    def callback_button_remove(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            self.model.remove_element(iter)

    def callback_button_down(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            next = self.model.iter_next(iter)
            if next is not None:
                self.model.swap_elements(iter, next)

    def callback_button_up(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            previous = self.model.iter_previous(iter)
            if previous is not None:
                self.model.swap_elements(iter, previous)

    def callback_button_duplicate(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            model.duplicate_element(iter)
