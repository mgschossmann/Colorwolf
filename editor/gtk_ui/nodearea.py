from gi.repository import Gtk
from gi.repository import Gdk
from gi.repository import GLib

from common import mutable
from . import node_widgets

class Nodearea(Gtk.DrawingArea):
    def __init__(self, graph, graph_view, *args, **kwds):
        super().__init__(*args, **kwds)
        self.graph_view = graph_view
        self.connect("draw", self.cb_draw)
        self.connect("scroll-event", self.cb_event)
        self.connect("motion-notify-event", self.cb_event)
        self.connect("button-press-event", self.cb_event)
        self.connect("button-release-event", self.cb_event)
        self.add_events(Gdk.EventMask.SCROLL_MASK)
        self.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK)

        self.graph = graph
        self.recalc_data = {}

        self.graph_editable = True

        self.graph_rect = mutable.Rect(0, 0, 0, 0)
        self.zoom = 1.00
        self.dpi = 1
        self.stddpi = 1 # constant
        self.unit_size = 100 # constant
        self.zoom_step_factor = 0.85 # constant
        self.size = mutable.Size(0, 0)
        self.rebuild_requested = True

        self.activeGrabs = []
        self.arising_connection = None

        self.uibuilder = node_widgets.GraphWidget()
        self.uibuilder.rebuild(self.graph)

        self.calculated = False

    def _recalc_uibuilder(self, cr):
        if self.rebuild_requested:
            self.uibuilder.rebuild(self.graph)
            self.rebuild_requested = False
        width = self.get_allocated_width()
        height = self.get_allocated_height()
        
        scale = self.zoom*self.dpi/self.stddpi

        self.graph_rect.x -= (width-self.size.w)/(2*scale*self.unit_size)
        self.graph_rect.y -= (height-self.size.h)/(2*scale*self.unit_size)
        
        self.size = mutable.Size(width, height)

        self.graph_rect.w = width/(scale*self.unit_size)
        self.graph_rect.h = height/(scale*self.unit_size)
        
        self.recalc_data.update({"drawing_area": self})
        self.recalc_data.update({"graph": self.graph})
        self.recalc_data.update({"graph_rect": self.graph_rect})
        self.recalc_data.update({"unit_size": mutable.Mutable(self.unit_size)})
        self.recalc_data.update({"scale": mutable.Mutable(scale)})

        try:
            self.recalc_data.update({"cr": cr})
            
            self.uibuilder.recalculate(mutable.Size(width, height), mutable.Position(0, 0), self.recalc_data)

            self.calculated = True
        finally:
            # cr really shouldn't be part of rcd
            # Apparently cr does not correctly get freed when there are python references to it remaining
            # after the draw. In very rare cases this can freeze the UI and XOrg
            self.recalc_data.update({"cr": None})

    def cb_draw(self, da, cr):
        self._recalc_uibuilder(cr)
        
        cr.identity_matrix()
        cr.translate(*self.translate_coordinates(self.get_toplevel(), 0, 0))
        self.uibuilder.draw(cr)

    def cb_event(self, da, evt):
        evt.da = da
        if self.calculated:
            for g in reversed(self.activeGrabs[:]):
                consumed = g.handle_event(evt)
                if g.destroyed is True:
                    self.activeGrabs.remove(g)
                if consumed:
                    return True

            if hasattr(evt, "x") and hasattr(evt, "y"):
                if self.uibuilder.propagate_event(evt):
                    return True
        return False
    
    def add_event_grab(self, event_grab):
        self.activeGrabs.append(event_grab)

    def set_graph(self, graph):
        self.graph = graph
        self.uibuilder.rebuild(self.graph)
        
    def set_graph_editable(self, value):
        self.graph_editable = value
