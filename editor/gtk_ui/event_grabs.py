from gi.repository import Gdk

from common import mutable

from .custom_event import CustomEvent


button_masks = {
    1: Gdk.ModifierType.BUTTON1_MASK,
    2: Gdk.ModifierType.BUTTON2_MASK,
    3: Gdk.ModifierType.BUTTON3_MASK,
    4: Gdk.ModifierType.BUTTON4_MASK,
    5: Gdk.ModifierType.BUTTON5_MASK
}

class EventGrab():
    def __init__(self):
        self.destroyed = False

    def handle_event(self, event):
        return False

    def destroy(self):
        self.destroyed = True

class KeyPressEventGrab(EventGrab):
    def __init__(self, keyvals):
        super().__init__()
        self.keyvals = keyvals
    
    def handle_event(self, event):
        if event.type == Gdk.EventType.KEY_PRESS:
            if event.keyval in self.keyvals:
                return self.action(event)

    def action(self, event):
        pass


class DragEventGrab(EventGrab):
    def __init__(self, da, event):
        super().__init__()
        self.da = da
        if event is not None:
            self.start_root_pos = mutable.Position(event.x_root, event.y_root)
            self.start_pixel_pos = mutable.Position(event.x, event.y) - da.uibuilder._position
            scale = self.da.zoom*self.da.dpi/self.da.stddpi*self.da.unit_size
            self.start_unit_pos = self.start_pixel_pos / scale
            self.button = event.button
        # if no event is given, this object can be initialized by setting the values after calling __init__
        else:
            self.start_root_pos = mutable.Position(0, 0)
            self.start_pixel_pos = mutable.Position(0, 0)
            self.start_unit_pos = mutable.Position(0, 0)
            self.button = 1

    def handle_event(self, event):
        if event.type == Gdk.EventType.SCROLL: # allow concurrent scrolling
            return False
        if event.type == Gdk.EventType.MOTION_NOTIFY:
            if event.state & button_masks[self.button] == button_masks[self.button]:
                return self.motion_step(event)
        if event.type == Gdk.EventType.BUTTON_RELEASE:
            if event.button == self.button:
                self.destroy()
                return self.finish(event)
        if event.type == Gdk.EventType.BUTTON_PRESS:
            return True
        return True # consume other events

    def motion_step(self, event):
        return False

    def finish(self, event):
        return False


# stops when the user clicks again
class ModifiedDragEventGrab(DragEventGrab):
    def __init__(self, da, event):
        super().__init__(da, event)
        self.pre_destroyed = False

    def handle_event(self, event):
        if event.type == Gdk.EventType.SCROLL: # allow concurrent scrolling
            return False
        if event.type == Gdk.EventType.MOTION_NOTIFY:
            if not self.pre_destroyed:
                return self.motion_step(event)
        if event.type == Gdk.EventType.BUTTON_PRESS:
            if event.button == self.button:
                self.pre_destroyed = True
                return self.finish(event)
        if event.type == Gdk.EventType.BUTTON_RELEASE:
            if self.pre_destroyed:
                self.destroy()
            return True
        return True # consume other events

class BackgroundDragEventGrab(DragEventGrab):
    def __init__(self, da, event):
        super().__init__(da, event)
        self.graph_start_pos = da.graph_rect.position()
        self.last_scale = self.da.zoom*self.da.dpi/self.da.stddpi*self.da.unit_size
        self.last_pos = self.start_root_pos

        self.did_move = False

    def motion_step(self, event):
        pos_delta = mutable.Position(event.x_root, event.y_root) - self.start_root_pos
        scale = self.da.zoom*self.da.dpi/self.da.stddpi*self.da.unit_size
        if scale != self.last_scale:
            self.start_root_pos = self.last_pos
            self.graph_start_pos = self.da.graph_rect.position()
            pos_delta = mutable.Position(event.x_root, event.y_root) - self.start_root_pos
        self.last_scale = scale
        self.last_pos = mutable.Position(event.x_root, event.y_root)
        
        new_graph_pos = self.graph_start_pos - pos_delta/scale
        self.da.graph_rect.x = new_graph_pos.x
        self.da.graph_rect.y = new_graph_pos.y
        self.da.queue_draw()

        self.did_move = True

        return True

    def finish(self, event):
        if not self.did_move:
            self.da.graph.deselect_nodes()
        self.da.graph_view.notify_selection_changed()
        return self.motion_step(event)

class HandleConnectingEventGrab(DragEventGrab):
    def get_pixel_pos_and_iwidget(self, event):
        drop_event = CustomEvent("handle_connecting_drop", event.x_root, event.y_root, event.x, event.y)
        drop_event.return_value = None
        drop_event.requested_direction = None
        if self.da.arising_connection.direction == "from_output":
            drop_event.requested_direction = "input"
        if self.da.arising_connection.direction == "from_input":
            drop_event.requested_direction = "output"
        
        if self.da.uibuilder.propagate_event(drop_event) and drop_event.return_value is not None:
            pixel_pos = drop_event.return_value.cb_handle_position
            return pixel_pos, drop_event.return_value
        else:
            pixel_pos = mutable.Position(event.x, event.y) - self.da.uibuilder._position
            return pixel_pos, None

    def motion_step(self, event):
        self.da.arising_connection.pixel_pos, _ = self.get_pixel_pos_and_iwidget(event)
        self.da.queue_draw()
        return True

    def finish(self, event):
        self.da.arising_connection.pixel_pos, iwidget = self.get_pixel_pos_and_iwidget(event)
        if self.da.arising_connection.direction == "from_output":
            if self.da.arising_connection.to_disconnect:
                if self.da.arising_connection.to_disconnect != iwidget:
                    self.da.arising_connection.to_disconnect.element.set_static()
                    self.da.rebuild_requested = True
                if self.da.arising_connection.to_disconnect == iwidget:
                    iwidget.element.connection_hidden = False
                    self.da.arising_connection = None
                    self.da.rebuild_requested = True
                    self.da.queue_draw()
                    return True
            
        if iwidget is not None:
            if self.da.arising_connection.direction == "from_output":
                if not iwidget.element.source == self.da.arising_connection.iwidget.element:
                    iwidget.element.connect(self.da.arising_connection.iwidget.element)
                    iwidget.element.connection_hidden = False
            if self.da.arising_connection.direction == "from_input":
                if not self.da.arising_connection.iwidget.element.source == iwidget.element:
                    self.da.arising_connection.iwidget.element.connect(iwidget.element)
                    self.da.arising_connection.iwidget.element.connection_hidden = False

            
        self.da.rebuild_requested = True
        self.da.arising_connection = None
        self.da.queue_draw()
        return True

class AppendNodeEventGrab(ModifiedDragEventGrab):
    def __init__(self, da, event, node):
        super().__init__(da, event)
        self.node = node
        start_pos = self.start_unit_pos + self.da.graph_rect.position()
        self.node.shown_position.x = start_pos.x
        self.node.shown_position.y = start_pos.y

        for selected_node in da.graph.selected_nodes.copy():
            selected_node.deselect()
        self.node.select()
        self.da.graph_view.notify_selection_changed()
        self.da.queue_draw()

    def motion_step(self, event, finish=False):
        scale = self.da.zoom*self.da.dpi/self.da.stddpi*self.da.unit_size
        current_unit_pos = (mutable.Position(event.x, event.y) - self.da.uibuilder._position) / scale
        new_position = self.da.graph_rect.position() + current_unit_pos
        self.node.shown_position = new_position
        if finish:
            self.node.set_position(new_position)

        self.da.queue_draw()
        return True

    def finish(self, event):
        return self.motion_step(event, finish=True)


class MoveNodesEventGrab(DragEventGrab):
    def __init__(self, da, event, nodes):
        super().__init__(da, event)
        self.nodes = nodes[:]

        self.start_positions = [node.shown_position.clone() for node in self.nodes]

        self.start_pos = self.start_unit_pos + self.da.graph_rect.position()

    def _motion_step_helper(self, event, finish):
        scale = self.da.zoom*self.da.dpi/self.da.stddpi*self.da.unit_size
        current_unit_pos = (mutable.Position(event.x, event.y) - self.da.uibuilder._position) / scale
        relative_pos = self.da.graph_rect.position() + current_unit_pos - self.start_pos

        for start_pos, node in zip(self.start_positions, self.nodes):
            new_position = start_pos + relative_pos
            node.shown_position = new_position
            if finish:
                node.set_position(new_position)

        self.da.queue_draw()
        return True

    def motion_step(self, event):
        return self._motion_step_helper(event, False)

    def finish(self, event):
        return self._motion_step_helper(event, True)

class ModifiedMoveNodesEventGrab(MoveNodesEventGrab, ModifiedDragEventGrab):
    pass


class NodeDragEventGrab(MoveNodesEventGrab):
    def __init__(self, da, event, nodes, select_after_move=None):
        super().__init__(da, event, nodes)
        self.moved = False
        self.select_after_move = select_after_move

    def motion_step(self, event):
        consume = super().motion_step(event)
        self.moved = True
        return consume

    def finish(self, event):
        consume = super().finish(event)
        if not self.moved and self.select_after_move is not None:
            self.da.graph.deselect_nodes()
            self.select_after_move.select()
            self.da.graph_view.notify_selection_changed()
            self.da.queue_draw()
        return consume


class NodeBackgroundKeyPressGrab(KeyPressEventGrab):
    def __init__(self, da):
        super().__init__([Gdk.KEY_Delete, Gdk.KEY_Insert])

    def action(self, event):
        if event.keyval == Gdk.KEY_Delete:
            event.da.graph.delete_selected_nodes()
            return True
        if event.keyval == Gdk.KEY_Insert:
            event.da.graph_view.duplicate_and_move_nodes()
            return True
        return False
