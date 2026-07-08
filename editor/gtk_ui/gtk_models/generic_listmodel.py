import random

from gi.repository import GObject
from gi.repository import Gtk
from gi.repository import Gdk

class GenericGtkListmodel(GObject.GObject, Gtk.TreeModel):

    # abstract
    column_types = [str, bool, bool]

    def __init__(self):
        GObject.GObject.__init__(self)
        self.stamp = random.randint(0, 2**31-1)

    # abstract
    def _num_rows(self):
        pass

    def _invalid_iter(self):
        iter = Gtk.TreeIter()
        iter.stamp = self.stamp
        iter.user_data = -1
        return iter

    def _iter_with_index(self, index):
        iter = Gtk.TreeIter()
        iter.stamp = self.stamp
        iter.user_data = index
        return iter

    def _index_from_iter(self, iter):
        if iter.stamp != self.stamp:
            return -1
        return iter.user_data

    def _index_from_path(self, path):
        indices = path.get_indices()
        if not len(indices) == 1:
            return -1
        index = indices[0]
        return index

    def _set_iter_invalid(self, iter):
        iter.user_data = -1

    def _set_iter_index(self, iter, index):
        iter.user_data = index


    def do_get_flags(self):
        return Gtk.TreeModelFlags.LIST_ONLY# | Gtk.TreeModelFlags.ITERS_PERSIST 

    def do_get_n_columns(self):
        return len(self.column_types)

    def do_get_column_type(self, index):
        return self.column_types[index]


    def do_get_iter(self, path):
        index = self._index_from_path(path)

        if index not in range(self._num_rows()):
            return (False, self._invalid_iter())

        iter = self._iter_with_index(index)
        return (True, iter)

    def do_get_path(self, iter):
        index = self._index_from_iter(iter)
        path = Gtk.TreePath((index, ))
        return path


    # abstract
    def get_cell(self, row, column):
        return

    def do_iter_children(self, parent):
        return (False, self._invalid_iter())

    def do_iter_has_child(self, iter):
        return False

    def do_iter_n_children(self, iter):
        if iter is None:
            return self._num_rows()
        else:
            return 0

    def do_get_value(self, iter, column):
        row = self._index_from_iter(iter)
        return self.get_cell(row, column)

    def do_iter_previous(self, iter):
        index = self._index_from_iter(iter)
        assert index in range(self._num_rows())
        new_index = index-1
        if new_index not in range(self._num_rows()):
            self._set_iter_invalid(iter)
            return False

        self._set_iter_index(iter, new_index)
        return True
    
    def do_iter_next(self, iter):
        index = self._index_from_iter(iter)
        assert index in range(self._num_rows())
        new_index = index+1
        if new_index not in range(self._num_rows()):
            self._set_iter_invalid(iter)
            return False

        self._set_iter_index(iter, new_index)
        return True

    def do_iter_nth_child(self, parent, n):
        if parent is None:
            if n in range(self._num_rows()):
                iter = self._iter_with_index(n)
                return (True, iter)
        return (False, self._invalid_iter())

    def do_iter_parent(self, child):
        return (False, self._invalid_iter())


    def emit_row_inserted(self, index):
        path = Gtk.TreePath((index, ))
        iter = self._iter_with_index(index)
        self.row_inserted(path, iter)

    def emit_row_deleted(self, index):
        self.row_deleted(Gtk.TreePath((index, )))

    def emit_row_changed(self, index):
        path = Gtk.TreePath((index, ))
        iter = self._iter_with_index(index)
        self.row_changed(path, iter)
        
    def emit_rows_reordered(self, indices):
        path = Gtk.TreePath(0)
        path.up()
        iter = None
        self.rows_reordered(path, iter, indices)


class DragAndDropReorderableGtkListmodel(GenericGtkListmodel, Gtk.TreeDragSource, Gtk.TreeDragDest):
    def __init__(self):
        GenericGtkListmodel.__init__(self)

    def do_drag_data_delete(self, path):
        # there is no row to delete, as the rows got swapped
        return False

    def do_drag_data_get(self, path, selection_data):
        text = str(self.stamp) + " " + path.to_string()
        selection_data.set(Gdk.SELECTION_TYPE_STRING, 8, text.encode("utf-8"))
        return True

    def do_row_draggable(self, path):
        return True
    

    def _get_path_from_selection_data(self, selection_data):
        text = selection_data.get_text()
        if text is None:
            print("warning: received unknown drop request")
            return None
        
        try:
            [stamp_str, path_str] = text.split(" ")
            got_stamp = int(stamp_str)
            if got_stamp != self.stamp:
                print("warning: received unknown drop request")
                return None
            src_path = Gtk.TreePath.new_from_string(path_str)
        except (ValueError, TypeError):
            src_path = None
        
        if src_path is None:
            print("warning: received unknown drop request")
            return None
        return src_path

    def _check_drag_and_drop_paths(self, src_path, dest_path):
        if src_path.get_depth() != 1 or dest_path.get_depth() != 1:
            return False
        else:
            return True
    
    def do_drag_data_received(self, dest_path, selection_data):
        src_path = self._get_path_from_selection_data(selection_data)
        if src_path is None:
            return False

        if not self._check_drag_and_drop_paths(src_path, dest_path):
            return False
        
        self.move_element(src_path, dest_path)
            
    def do_row_drop_possible(self, dest_path, selection_data):
        src_path = self._get_path_from_selection_data(selection_data)
        if src_path is None:
            return False

        if not self._check_drag_and_drop_paths(src_path, dest_path):
            return False

        return True
