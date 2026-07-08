from .generic_listmodel import DragAndDropReorderableGtkListmodel

from editor.graph_instance import GraphInstance

class StepsTreeModel(DragAndDropReorderableGtkListmodel):
    column_types = [str, bool, bool, str]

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
            self.pipeline.remove_steps_treemodel(self)

        self.pipeline = pipeline
        if self.pipeline is not None:
            self.pipeline.add_steps_treemodel(self)
        
        new_length = self._num_rows()
        for i in range(new_length):
            self.emit_row_inserted(i)

    def set_graph_view(self, graph_view):
        self.graph_view = graph_view

        for i in range(self._num_rows()):
            self.emit_row_changed(i)

    def _num_rows(self):
        if self.pipeline is not None:
            return len(self.pipeline.steps)
        else:
            return 0

    def _nth_element(self, n):
        return self.pipeline.steps[n]


    def get_cell(self, row, column):
        if row in range(self._num_rows()):
            step = self._nth_element(row)
            if column == 0:
                return step.name.value
            if column == 1:
                return step.enabled
            if column == 2:
                if self.graph_view is None:
                    return False
                return step == self.graph_view.graph
            if column == 3:
                return "dialog-error" if step.error_condition else ""
        raise RuntimeError("invalid iterator or column provided")


    def set_name(self, iter, name):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            step = self._nth_element(index)
            step.set_name(name)
        else:
            raise RuntimeError("invalid iterator provided")

    def set_enabled(self, iter, enabled):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            step = self._nth_element(index)
            step.set_enabled(enabled)
        else:
            raise RuntimeError("invalid iterator provided")

    def toggle_enabled(self, iter):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            step = self._nth_element(index)
            step.set_enabled(not step.enabled)
        else:
            raise RuntimeError("invalid iterator provided")

    def show_step(self, iter):
        index = self._index_from_iter(iter)
        if index in range(self._num_rows()):
            step = self._nth_element(index)
            self.graph_view.display_graph_instance(GraphInstance(step))
        else:
            raise RuntimeError("invalid iterator provided")

    def add_new_element_after(self, iter):
        if iter is None:
            position = None
        else:
            position = self._index_from_iter(iter)+1
            if position == 0:
                print("warning: StepsTreeModel.add_new_step_after got invalid iter")
        if self.pipeline is not None:
            self.pipeline.add_new_step("Step " + str(self._num_rows()+1), position)

    def duplicate_element(self, iter):
        if iter is None:
            print("warning: StepsTreeModel.duplicate_step got invalid iter")
        position = self._index_from_iter(iter)
        if position == -1:
            print("warning: StepsTreeModel.duplicate_step got invalid iter")
        if self.pipeline is not None:
            self.pipeline.duplicate_step(position)

    def remove_element(self, iter):
        if iter is not None:
            position = self._index_from_iter(iter)
            if position == -1:
                print("warning: StepsTreeModel.remove_step got invalid iter")
            if self.pipeline is not None:
                self.pipeline.remove_step(position)

    def swap_elements(self, iter1, iter2):
        if iter1 is None or iter2 is None:
            print("warning: StepsTreeModel.swap_steps got invalid iter")

        position1 = self._index_from_iter(iter1)
        position2 = self._index_from_iter(iter2)

        if position1 == -1 or position2 == -1:
            print("warning: StepsTreeModel.swap_steps got invalid iter")

        if self.pipeline is not None:
            self.pipeline.swap_steps(position1, position2)

    def move_element(self, src_path, dest_path):
        src_position = self._index_from_path(src_path)
        dest_position = self._index_from_path(dest_path)

        if src_position not in range(self._num_rows()):
            print(f"warning: StepsTreeModel.move_step got invalid src_path: {src_path.to_string()}")

        if dest_position == -1:
            print(f"warning: StepsTreeModel.move_step got invalid dest_path: {dest_path.to_string()}")

        if self.pipeline is not None:
            self.pipeline.move_step(src_position, dest_position)


    def notify_step_added(self, index):
        self.emit_row_inserted(index)
        if self.pipeline is not None:
            if self.graph_view is not None:
                self.graph_view.display_graph_instance(GraphInstance(self.pipeline.steps[index]))

    def notify_step_removed(self, index):
        self.emit_row_deleted(index)
        if self.pipeline is not None:
            if self.graph_view is not None:
                if self.graph_view.graph not in self.pipeline.steps:
                    self.graph_view.display_dummy_graph_instance()

    def notify_step_modified(self, index):
        self.emit_row_changed(index)

    def notify_steps_reordered(self, indices):
        self.emit_rows_reordered(indices)

    def notify_different_graph_shown(self, previous_graph, new_graph):
        if self.pipeline is not None:
            if previous_graph in self.pipeline.steps:
                previous_index = self.pipeline.steps.index(previous_graph)
                self.emit_row_changed(previous_index)
            if new_graph in self.pipeline.steps:
                new_index = self.pipeline.steps.index(new_graph)
                self.emit_row_changed(new_index)
