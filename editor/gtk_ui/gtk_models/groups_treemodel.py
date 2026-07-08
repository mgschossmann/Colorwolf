from editor.graph_instance import GraphInstance

from .generic_listmodel import DragAndDropReorderableGtkListmodel

from gi.repository import Gtk

class GroupsTreeModel(DragAndDropReorderableGtkListmodel):
    column_types = [str, bool, str]

    def __init__(self, pipeline, graph_view):
        super().__init__()
        self.pipeline = None
        self.graph_view = None
        self.set_pipeline(pipeline)
        self.set_graph_view(graph_view)

    def set_pipeline(self, pipeline):
        old_length = self._num_rows()

        for _ in range(old_length):
            self.emit_row_deleted(0)

        if self.pipeline is not None:        
            self.pipeline.remove_groups_treemodel(self)

        self.pipeline = pipeline
        if self.pipeline is not None:
            self.pipeline.add_groups_treemodel(self)
        
        new_length = self._num_rows()
        for i in range(new_length):
            self.emit_row_inserted(i)

    def set_graph_view(self, graph_view):
        self.graph_view = graph_view

        for i in range(self._num_rows()):
            self.emit_row_changed(i)

    def _num_rows(self):
        if self.pipeline is not None:
            return len(self.pipeline.groups)
        else:
            return 0

    def _nth_element(self, n):
        return self.pipeline.groups[n]


    def get_cell(self, row, column):
        if row in range(self._num_rows()):
            group = self._nth_element(row)
            if column == 0:
                return group.name.value
            if column == 1:
                if self.graph_view is None:
                    return False
                return group == self.graph_view.graph
            if column == 2:
                return "dialog-error" if group.error_condition else ""

        raise RuntimeError("invalid iterator or column provided")


    def set_name(self, iter, name):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            group = self._nth_element(index)
            group.set_name(name)
        else:
            raise RuntimeError("invalid iterator provided")

    def show_group(self, iter):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            group = self._nth_element(index)
            self.graph_view.display_graph_instance(GraphInstance(group))
        else:
            raise RuntimeError("invalid iterator provided")

    def add_new_element_after(self, iter):
        if iter is None:
            position = None
        else:
            position = self._index_from_iter(iter)+1
            if position == 0:
                print("warning: GroupsTreeModel.add_new_group_after got invalid iter")
        if self.pipeline is not None:
            self.pipeline.add_new_group("Group " + str(self._num_rows()+1), position)

    def duplicate_element(self, iter):
        if iter is None:
            print("warning: GroupsTreeModel.duplicate_group got invalid iter")
        position = self._index_from_iter(iter)
        if position == -1:
            print("warning: GroupsTreeModel.duplicate_group got invalid iter")
        if self.pipeline is not None:
            self.pipeline.duplicate_group(position)

    def remove_element(self, iter):
        if iter is not None:
            position = self._index_from_iter(iter)
            if position == -1:
                print("warning: GroupsTreeModel.remove_group got invalid iter")
            if self.pipeline is not None:
                group = self.pipeline.groups[position]
                if len(group.instancing_nodes) != 0:
                    instancing_graphs = {n.graph for n in group.instancing_nodes}
                    instancing_steps = [g for g in instancing_graphs if g.is_step()]
                    instancing_groups = [g for g in instancing_graphs if g.is_group()]

                    text = ""
                    for instancing_step in instancing_steps:
                        text += f"  Step \"{instancing_step.name.value}\"\n"
                    for instancing_group in instancing_groups:
                        text += f"  Group \"{instancing_group.name.value}\"\n"

                    dialog = Gtk.Dialog.new()

                    dialog.add_buttons(
                        Gtk.STOCK_CANCEL,
                        Gtk.ResponseType.CANCEL,
                        Gtk.STOCK_APPLY,
                        Gtk.ResponseType.OK,
                    )

                    header_label = Gtk.Label.new(
                        f"Deleting group \"{group.name.value}\" will delete instances within:"
                    )
                    header_label.props.margin = 8

                    label = Gtk.Label.new(text)
                    label.set_justify(Gtk.Justification.LEFT)
                    label.set_halign(Gtk.Align.START)
                    label.set_hexpand(True)


                    scrolled_tree_view = Gtk.ScrolledWindow()
                    scrolled_tree_view.add(label)
                    scrolled_tree_view.props.margin_left = 8
                    scrolled_tree_view.props.margin_right = 8

                    dialog.get_content_area().pack_end(scrolled_tree_view, True, True, 0)
                    dialog.get_content_area().pack_end(header_label, False, False, 0)
                    dialog.get_content_area().show_all()

                    response = dialog.run()
                    dialog.destroy()
                    if response != Gtk.ResponseType.OK:
                        return
                self.pipeline.remove_group(position)

    def swap_elements(self, iter1, iter2):
        if iter1 is None or iter2 is None:
            print("warning: GroupsTreeModel.swap_groups got invalid iter")

        position1 = self._index_from_iter(iter1)
        position2 = self._index_from_iter(iter2)

        if position1 == -1 or position2 == -1:
            print("warning: GroupsTreeModel.swap_groups got invalid iter")

        if self.pipeline is not None:
            self.pipeline.swap_groups(position1, position2)

    def move_element(self, src_path, dest_path):
        src_position = self._index_from_path(src_path)
        dest_position = self._index_from_path(dest_path)

        if src_position not in range(self._num_rows()):
            print(f"warning: GroupsTreeModel.move_group got invalid src_path: {src_path.to_string()}")

        if dest_position == -1:
            print(f"warning: GroupsTreeModel.move_group got invalid dest_path: {dest_path.to_string()}")

        if self.pipeline is not None:
            self.pipeline.move_group(src_position, dest_position)


    def notify_group_added(self, index, show_group=True):
        self.emit_row_inserted(index)
        if self.pipeline is not None:
            if self.graph_view is not None:
                if show_group:
                    self.graph_view.display_graph_instance(GraphInstance(self.pipeline.groups[index]))

                self.graph_view.update_append_menu()

    def notify_group_removed(self, index):
        self.emit_row_deleted(index)
        if self.pipeline is not None:
            if self.graph_view is not None:
                if self.graph_view.graph not in self.pipeline.groups:
                    self.graph_view.display_dummy_graph_instance()

                self.graph_view.update_append_menu()

    def notify_group_modified(self, index):
        self.emit_row_changed(index)

        if self.graph_view is not None:
            self.graph_view.update_append_menu()

    def notify_groups_reordered(self, indices):
        self.emit_rows_reordered(indices)

        if self.graph_view is not None:
            self.graph_view.update_append_menu()

    def notify_different_graph_shown(self, previous_graph, new_graph):
        if self.pipeline is not None:
            if previous_graph in self.pipeline.groups:
                previous_index = self.pipeline.groups.index(previous_graph)
                self.emit_row_changed(previous_index)
            if new_graph in self.pipeline.groups:
                new_index = self.pipeline.groups.index(new_graph)
                self.emit_row_changed(new_index)
