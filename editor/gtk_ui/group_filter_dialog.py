from gi.repository import Gtk
from gi.repository import GObject


class _GroupWrapper(GObject.GObject):
    def __init__(self, group):
        super().__init__()
        self.group = group


class GroupFilterDialog(Gtk.Dialog):
    def __init__(self, parent_window, pipeline):
        super().__init__(self, title="Select groups ...", parent=parent_window)
        self.destroyed = False
        self.pipeline = pipeline
        self.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK,
            Gtk.ResponseType.OK,
        )

        # exported, name, included, group_wrapper
        self.model = Gtk.ListStore(bool, str, bool, _GroupWrapper)

        self.tree_view = Gtk.TreeView(model=self.model)
        self.tree_view.set_search_column(-1)


        exported_renderer = Gtk.CellRendererToggle(activatable=True)
        exported_renderer.connect("toggled", self.callback_exported_edited)
        exported_column = Gtk.TreeViewColumn("Export", exported_renderer, active=0)
        self.tree_view.append_column(exported_column)

        name_renderer = Gtk.CellRendererText()
        name_column = Gtk.TreeViewColumn("Group", name_renderer, text=1)
        name_column.set_property("expand", True)
        self.tree_view.append_column(name_column)

        included_renderer = Gtk.CellRendererToggle()
        included_column = Gtk.TreeViewColumn("Dependency", included_renderer, active=2)
        self.tree_view.append_column(included_column)


        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(self.tree_view)

        self.get_content_area().pack_end(scrolled_tree_view, True, True, 0)

        self.get_content_area().show_all()
        
        self.set_default_size(400, 600)

    def callback_exported_edited(self, cell_renderer_toggle, path):
        iter = self.model.get_iter_from_string(path)
        if iter:
            self.model.set_value(iter, 0, not self.model.get_value(iter, 0))
            self.update_included()

    def update_included(self):
        dependencies = set()
        for exported, name, included, group_wrapper in self.model:
            if exported:
                dependencies = dependencies.union(group_wrapper.group.group_dependencies)

        for row in self.model:
            row[2] = row[3].group in dependencies


    def run(self):
        if self.destroyed:
            raise RuntimeError("Attempt to run GroupExportDialog twice")

        for group in self.pipeline.groups:
            group.update_group_dependencies_if_needed()
            self.model.append([False, group.name.value, False, _GroupWrapper(group)])

        response = super().run()

        included_groups = [row[2] for row in self.model]

        self.destroy()
        self.destroyed = True

        if response == Gtk.ResponseType.OK:
            # this is inefficient, serializing happens twice
            copied_pipeline = self.pipeline.clone()
            copied_pipeline.steps = []

            # this can later lead to exceptions when saving the pipeline if groups depend on variables
            # however, we do not want to save groups that depend on variables
            # in future, it should not be possible to create groups that depend on variables
            copied_pipeline.variables = []

            for index in range(len(included_groups)-1, -1, -1):
                if not included_groups[index]:
                    copied_pipeline.remove_group(index)

            return copied_pipeline

        return None
