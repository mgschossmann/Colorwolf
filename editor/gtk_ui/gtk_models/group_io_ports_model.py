from .generic_listmodel import DragAndDropReorderableGtkListmodel

class PortsTreeModel(DragAndDropReorderableGtkListmodel):
    column_types = [str]

    def __init__(self, group, direction, graph_view):
        super().__init__()
        self.group = None
        self.graph_view = None

        self.direction = direction

        if self.direction not in ["inputs", "outputs"]:
            raise ValueError("direction must be either 'inputs' or 'outputs'")

        self.set_group(group)
        self.set_graph_view(graph_view)

    def set_group(self, group):
        old_length = self._num_rows()

        for _ in range(old_length):
            self.emit_row_deleted(0)

        if self.group is not None:        
            self.group.remove_ports_treemodel(self)

        self.group = group
        if self.group is not None:
            self.group.add_ports_treemodel(self)
        
        new_length = self._num_rows()
        for i in range(new_length):
            self.emit_row_inserted(i)

    def set_graph_view(self, graph_view):
        self.graph_view = graph_view

        for i in range(self._num_rows()):
            self.emit_row_changed(i)

    def _num_rows(self):
        if self.group is not None:
            if self.direction == "inputs":
                return len(self.group.inputs)
            else:
                return len(self.group.outputs)
        else:
            return 0

    def _nth_element(self, n):
        if self.direction == "inputs":
            return self.group.inputs[n]
        else:
            return self.group.outputs[n]
        


    def get_cell(self, row, column):
        if row in range(self._num_rows()):
            port = self._nth_element(row)
            if column == 0:
                return port.title.value
        raise RuntimeError("invalid iterator or column provided")


    def set_name(self, iter, name):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            port = self._nth_element(index)
            port.set_name(name)
        else:
            raise RuntimeError("invalid iterator provided")


    def add_new_element_after(self, iter):
        if iter is None:
            position = None
        else:
            position = self._index_from_iter(iter)+1
            if position == 0:
                print("warning: PortsTreeModel.add_new_port_after got invalid iter")
        if self.group is not None:
            if self.direction == "inputs":
                self.group.add_input("Input" + str(self._num_rows()+1), position)
            else:
                self.group.add_output("Output" + str(self._num_rows()+1), position)

    def duplicate_element(self, iter):
        if iter is None:
            print("warning: PortsTreeModel.duplicate_element got invalid iter")
        position = self._index_from_iter(iter)
        if position == -1:
            print("warning: PortsTreeModel.duplicate_element got invalid iter")
        if self.group is not None:
            self.group.duplicate_port(self.direction, position)

    def remove_element(self, iter):
        if iter is not None:
            position = self._index_from_iter(iter)
            if position == -1:
                print("warning: PortsTreeModel.remove_port got invalid iter")
            if self.group is not None:
                if self.direction == "inputs":
                    self.group.remove_input(position)
                else:
                    self.group.remove_output(position)

    def swap_elements(self, iter1, iter2):
        if iter1 is None or iter2 is None:
            print("warning: PortsTreeModel.swap_ports got invalid iter")

        position1 = self._index_from_iter(iter1)
        position2 = self._index_from_iter(iter2)

        if position1 == -1 or position2 == -1:
            print("warning: PortsTreeModel.swap_ports got invalid iter")

        if self.group is not None:
            self.group.swap_ports(self.direction, position1, position2)

    def move_element(self, src_path, dest_path):
        src_position = self._index_from_path(src_path)
        dest_position = self._index_from_path(dest_path)

        if src_position not in range(self._num_rows()):
            print(f"warning: PortsTreeModel.move_port got invalid src_path: {src_path.to_string()}")

        if dest_position == -1:
            print(f"warning: PortsTreeModel.move_port got invalid dest_path: {dest_path.to_string()}")

        if self.group is not None:
            self.group.move_port(self.direction, src_position, dest_position)


    def notify_port_added(self, direction, index):
        if direction == self.direction:
            self.emit_row_inserted(index)

    def notify_port_removed(self, direction, index):
        if direction == self.direction:
            self.emit_row_deleted(index)

    def notify_port_modified(self, direction, index):
        if direction == self.direction:
            self.emit_row_changed(index)

    def notify_ports_reordered(self, direction, indices):
        if direction == self.direction:
            self.emit_rows_reordered(indices)
