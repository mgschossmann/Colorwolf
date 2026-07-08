from gi.repository import Gtk

class MenuLocationChooserDialog(Gtk.Dialog):
    def __init__(self, parent_window, old_location, model):
        super().__init__(self, title="Choose menu location...", parent=parent_window)

        self.destroyed = False
        self.model = model

        self.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_APPLY,
            Gtk.ResponseType.OK,
        )

        self.tree_view = Gtk.TreeView(model=self.model)
        self.tree_view.set_search_column(-1)

        self.selection = self.tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)

        key_name_renderer = Gtk.CellRendererText()
        key_name_renderer.connect("edited", self.callback_category_edited)
        key_name_renderer.set_property("editable", True)
        key_name_column = Gtk.TreeViewColumn("Key", key_name_renderer, text=0)
        key_name_column.set_property("expand", True)
        self.tree_view.append_column(key_name_column)

        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(self.tree_view)


        add_button = Gtk.Button.new_from_icon_name("gtk-add", Gtk.IconSize.BUTTON)
        add_button.connect("clicked", self.add_button_callback)
        button_container = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        button_container.pack_start(add_button, False, False, 8)

        self.get_content_area().pack_end(button_container, False, False, 4)
        self.get_content_area().pack_end(scrolled_tree_view, True, True, 0)

        self.get_content_area().show_all()
        
        self.set_default_size(400, 600)

        location_iter = self.get_iter_for_location(self.model.get_iter_first(), old_location)
        if location_iter is not None:
            self.tree_view.expand_to_path(self.model.get_path(location_iter))
            self.selection.select_iter(location_iter)

        
    def get_iter_for_location(self, parent_iter, remaining_location):
        if len(remaining_location) == 0:
            return parent_iter

        iter = self.model.iter_children(parent_iter)
        while iter is not None:
            category = self.model.get_value(iter, 0)
            if category == remaining_location[0]:
                return self.get_iter_for_location(iter, remaining_location[1:])
            iter = self.model.iter_next(iter)
        return None

    def add_button_callback(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            new_iter = model.append(iter, ["New Category"])
            self.tree_view.expand_row(self.model.get_path(iter), False)
            self.selection.select_iter(new_iter)


    def callback_category_edited(self, cell_renderer_text, path, new_text):
        iter = self.model.get_iter_from_string(path)
        self.model.set_value(iter, 0, new_text)

    def run(self):
        if self.destroyed:
            raise RuntimeError("Attempt to run MenuLocationChooserDialog twice")

        response = super().run()

        result = None

        if response == Gtk.ResponseType.OK:
            model, iter = self.selection.get_selected()
            if iter is not None:
                path = []
                while iter is not None:
                    path.insert(0, model.get_value(iter, 0))
                    iter = model.iter_parent(iter)
                result = path[1:]

        self.destroy()
        self.destroyed = True

        return result
