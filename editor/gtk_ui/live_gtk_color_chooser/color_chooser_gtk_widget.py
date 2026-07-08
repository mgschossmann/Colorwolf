from gi.repository import Gtk
from gi.repository import Gdk
from gi.repository import GLib

from common import mutable

from editor.naui.widgets import TransparentContent
from .color_chooser_naui_widget import HSVChooser
from .color_chooser_model import ColorChooserState

class ColorChooserGtkWidget(Gtk.DrawingArea):
    def __init__(self, *args, **kwds):
        super().__init__(*args, **kwds)
        self.connect("draw", self.cb_draw)
        #self.connect("scroll-event", self.cb_event)
        self.connect("motion-notify-event", self.cb_event)
        self.connect("button-press-event", self.cb_event)
        self.connect("button-release-event", self.cb_event)
        #self.add_events(Gdk.EventMask.SCROLL_MASK)
        self.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK)

        self.recalc_data = {}

        self.dpi = 1
        self.stddpi = 1 # constant
        self.size = mutable.Size(0, 0)
        self.rebuild_requested = True

        self.activeGrabs = []

        self.model = ColorChooserState()
        self.uibuilder = TransparentContent(HSVChooser())
        self.uibuilder.rebuild(self.model)
        self.model.set_gtk_widget(self)

        scale = self.dpi/self.stddpi
        self.recalc_data.update({"drawing_area": self})
        self.recalc_data.update({"scale": mutable.Mutable(scale)})
        self.recalc_data.update({"cr": None})

        self.required_size = self.uibuilder.get_required_size(self.recalc_data)
        self.set_size_request(self.required_size.w, self.required_size.h)

    def cb_draw(self, da, cr):
        if self.rebuild_requested:
            self.uibuilder.rebuild(self.model)
            self.rebuild_requested = False

        width = self.get_allocated_width()
        height = self.get_allocated_height()
        scale = self.dpi/self.stddpi

        self.size = mutable.Size(width, height)

        self.recalc_data.update({"drawing_area": self})
        self.recalc_data.update({"scale": mutable.Mutable(scale)})
        try:
            self.recalc_data.update({"cr": cr})

            new_required_size = self.uibuilder.get_required_size(self.recalc_data)
            if new_required_size.w != self.required_size.w or new_required_size.h != self.required_size.h:
                self.required_size = new_required_size
                # changes might get visible on the next draw (triggered by set_size_request)
                self.set_size_request(self.required_size.w, self.required_size.h)
            
            self.uibuilder.recalculate(mutable.Size(width, height), mutable.Position(0, 0), self.recalc_data)

            self.uibuilder.draw(cr)
        finally:
            # Apparently cr does not correctly get freed when there are still python references
            # to it after the draw. In very rare cases this can freeze the UI and XOrg
            self.recalc_data.update({"cr": None})

    def cb_event(self, da, evt):
        for g in reversed(self.activeGrabs[:]):
            consumed = g.handle_event(evt)
            if g.destroyed:
                self.activeGrabs.remove(g)
            if consumed:
                return True

        if hasattr(evt, "x") and hasattr(evt, "y"):
            if self.uibuilder.propagate_event(evt):
                return True
        return False
    
    def add_event_grab(self, event_grab):
        self.activeGrabs.append(event_grab)

    def get_model(self):
        return self.model
