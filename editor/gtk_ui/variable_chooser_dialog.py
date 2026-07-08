from gi.repository import Gtk

def create_variable_chooser_dialog(mutable_value, editor_ui, parent_window):
    dialog = Gtk.Dialog(
        title="Select input variable...", parent=parent_window
    )
    dialog.add_buttons(
        Gtk.STOCK_CANCEL,
        Gtk.ResponseType.CANCEL,
        Gtk.STOCK_OK,
        Gtk.ResponseType.OK,
    )

    tree_view = Gtk.TreeView(model=editor_ui.graph_view.variables_view.sorted_model)


    selection = tree_view.get_selection()
    selection.set_mode(Gtk.SelectionMode.SINGLE)

    tree_view.connect("focus", lambda *args : True) # prevents autoselection on focus
    
    if mutable_value.value is None:
        selection.unselect_all()
    else:
        iter = editor_ui.graph_view.variables_view.sorted_model.get_iter_first()
        while iter is not None:
            if editor_ui.graph_view.variables_view.sorted_model.get_value(iter, 5).variable == mutable_value.value:
                selection.select_iter(iter)
            iter = editor_ui.graph_view.variables_view.sorted_model.iter_next(iter)


    variable_name_renderer = Gtk.CellRendererText()
    tree_view.append_column(Gtk.TreeViewColumn("Name", variable_name_renderer, text=0))

    variable_type_renderer = Gtk.CellRendererText()
    tree_view.append_column(Gtk.TreeViewColumn("Type", variable_type_renderer, text=1))

    length_renderer = Gtk.CellRendererText()
    tree_view.append_column(Gtk.TreeViewColumn("Length", length_renderer, text=4))
    

    scrolled_tree_view = Gtk.ScrolledWindow()
    scrolled_tree_view.add(tree_view)

    scrolled_tree_view.show_all()

    dialog.get_content_area().pack_end(scrolled_tree_view, True, True, 0)
    
    dialog.set_default_size(300, 600)

    response = dialog.run()

    if response == Gtk.ResponseType.OK:
        model, iter = selection.get_selected()
        if iter is not None:
            variable_wrapper = model.get_value(iter, 5)
            mutable_value.value = variable_wrapper.variable
    dialog.destroy()
