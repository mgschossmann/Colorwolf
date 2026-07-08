import math
from functools import partial

from gi.repository import Gdk

from editor.naui.widget import Widget
from common import mutable
from editor import naui

from .arising_connection import ArisingConnection
from . import event_grabs

class BackgroundWidget(Widget):
    def __init__(self, *, wdclass="background", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("background_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("fraction_line_color", mutable.Color(1.0, 1.0, 1.0, 1.0))
        self.default_data_update("unit_line_color", mutable.Color(1.0, 1.0, 1.0, 1.0))
        self.default_data_update("axis_color", mutable.Color(1.0, 1.0, 1.0, 1.0))
        self.default_data_update("divisions", mutable.Mutable(5))

    def draw(self, cr):
        cr.set_source_rgba(self._bgcolor.r, self._bgcolor.g, self._bgcolor.b, self._bgcolor.a)
        cr.rectangle(0, 0, self._size.w, self._size.h)
        cr.fill()

        if self._draw_solid:
            cr.set_source_rgba(self._fraction_color.r, self._fraction_color.g, self._fraction_color.b, 0.5*self._fraction_color.a)
            cr.rectangle(0, 0, self._size.w, self._size.h)
            cr.fill()
        
        cr.set_source_rgba(self._fraction_color.r, self._fraction_color.g, self._fraction_color.b, self._fraction_color.a)
        cr.set_line_width(1.0)
        for xpos in self._vertical_fractions:
            cr.move_to(xpos+0.5, 0.5)
            cr.line_to(xpos+0.5, self._size.h-0.5)
        for ypos in self._horizontal_fractions:
            cr.move_to(0.5, ypos+0.5)
            cr.line_to(self._size.w-0.5, ypos+0.5)
        cr.stroke()
        
        cr.set_source_rgba(self._unit_line_color.r, self._unit_line_color.g, self._unit_line_color.b, self._unit_line_color.a)
        cr.set_line_width(1.0)
        for xpos in self._vertical_units:
            cr.move_to(xpos+0.5, 0.5)
            cr.line_to(xpos+0.5, self._size.h-0.5)
        for ypos in self._horizontal_units:
            cr.move_to(0.5, ypos+0.5)
            cr.line_to(self._size.w-0.5, ypos+0.5)
        cr.stroke()
        
        cr.set_source_rgba(self._axis_color.r, self._axis_color.g, self._axis_color.b, self._axis_color.a)
        cr.set_line_width(1.0)
        for xpos in self._vertical_axis:
            cr.move_to(xpos+0.5, 0.5)
            cr.line_to(xpos+0.5, self._size.h-0.5)
        for ypos in self._horizontal_axis:
            cr.move_to(0.5, ypos+0.5)
            cr.line_to(self._size.w-0.5, ypos+0.5)
        cr.stroke()

    def recalc_function(self, rcd):
        self._bgcolor = self.get_data("background_color")
        self._fraction_color = self.get_data("fraction_line_color")
        self._unit_line_color = self.get_data("unit_line_color")
        self._axis_color = self.get_data("axis_color")
        divisions = self.get_data("divisions").value
        graph_rect = rcd["graph_rect"]
        unit_size = rcd["unit_size"].value
        scale = rcd["scale"].value

        self._drawing_area = rcd["drawing_area"]

        self._vertical_units = []
        self._vertical_axis = []
        self._vertical_fractions = []

        self._horizontal_units = []
        self._horizontal_axis = []
        self._horizontal_fractions = []

        self._draw_solid = False
        if unit_size/divisions*scale < 3:
            self._draw_solid = True
            
            # drawing axis
            xpos = math.floor((0-graph_rect.x)*scale*unit_size)
            self._vertical_axis.append(xpos)

            ypos = math.floor((0-graph_rect.y)*scale*unit_size)
            self._horizontal_axis.append(ypos)
        
        if not self._draw_solid:
            first_line_w = int(graph_rect.x*divisions)
            num_units_w = int(self._size.w/(scale*unit_size)*divisions)+1
            for i in range(first_line_w, first_line_w+num_units_w):
                xpos = math.floor((i/divisions-graph_rect.x)*scale*unit_size)
                if i == 0:
                    self._vertical_axis.append(xpos)
                elif i % divisions == 0:
                    self._vertical_units.append(xpos)
                else:
                    self._vertical_fractions.append(xpos)

            first_line_h = int(graph_rect.y*divisions)
            num_units_h = int(self._size.h/(scale*unit_size)*divisions)+1
            for i in range(first_line_h, first_line_h+num_units_h):
                ypos = math.floor((i/divisions-graph_rect.y)*scale*unit_size)
                if i == 0:
                    self._horizontal_axis.append(ypos)
                elif i % divisions == 0:
                    self._horizontal_units.append(ypos)
                else:
                    self._horizontal_fractions.append(ypos)

    def handle_event(self, event, relpos):
        if event.type == Gdk.EventType.BUTTON_PRESS:
            if event.button == 1 or event.button == 2:
                self._drawing_area.add_event_grab(event_grabs.BackgroundDragEventGrab(
                    self._drawing_area, 
                    event
                   ))
                return True
            if event.button == 3:
                event.da.graph.deselect_nodes()
                event.da.graph_view.notify_selection_changed()
                event.da.queue_draw()
                if self._drawing_area.graph_editable:
                    event.da.graph_view.menu_Append.popup_at_pointer(event)
                    return True
        if event.type == Gdk.EventType.SCROLL:
            zoom_new = 0
            da = self._drawing_area
            if (event.direction == Gdk.ScrollDirection.UP):
                zoom_new = da.zoom/da.zoom_step_factor
                if zoom_new > 50:
                    zoom_new = da.zoom
            if (event.direction == Gdk.ScrollDirection.DOWN):
                zoom_new = da.zoom*da.zoom_step_factor
            if zoom_new != 0:
                da.graph_rect.x -= relpos.x/da.dpi*da.stddpi/da.unit_size/zoom_new - relpos.x/da.dpi*da.stddpi/da.unit_size/da.zoom
                da.graph_rect.y -= relpos.y/da.dpi*da.stddpi/da.unit_size/zoom_new - relpos.y/da.dpi*da.stddpi/da.unit_size/da.zoom
                da.zoom = zoom_new
                da.queue_draw()
            return True
        return False


class GraphWidget(naui.widgets.Overlay):
    def __init__(self, *, wdclass="graph_widget", **kwargs):
        self.background = BackgroundWidget()
        self.connection_container = naui.widgets.OverlayDynamic(wdclass="connection_container")
        self.node_container = naui.widgets.OverlayDynamic(wdclass="node_container")
        self.arising_connection_container = ArisingConnectionWidget(wdclass="arising_connection_container")

        children = [self.background, self.connection_container, self.node_container, self.arising_connection_container]
        super().__init__(children, wdclass=wdclass, **kwargs)

        self.event_grab_already_added = False


    # necessary, as the order of rebuilds matters here
    def recalc_function(self, rcd):
        self.background.recalculate(self._size, self._position, rcd)
        self.node_container.recalculate(self._size, self._position, rcd)
        self.connection_container.recalculate(self._size, self._position, rcd)
        self.arising_connection_container.recalculate(self._size, self._position, rcd)

        if not self.event_grab_already_added:
            rcd["drawing_area"].add_event_grab(event_grabs.NodeBackgroundKeyPressGrab(rcd["drawing_area"]))
            self.event_grab_already_added = True

    def rebuild(self, new_datasource):
        self._datasource = new_datasource
        graph = self.get_data("graph")
        graph.update_input_connections()

        super().rebuild(new_datasource)


class ConnectionWidget(Widget):
    def __init__(self, *, wdclass="connection_widget", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("thickness", mutable.Mutable(1))
        self.default_data_update("color", mutable.Color(1, 1, 1, 1))
    
    def recalc_function(self, rcd):
        self._will_draw = True
        self._color = self.get_data("color")

        unscaled_connection_thickness = self.get_data("thickness").value
        scale = rcd["scale"].value
        self._thickness = int(unscaled_connection_thickness*scale)
        if self._thickness == 0 and unscaled_connection_thickness*scale > 0:
            self._thickness = 1

        self.recalc_start_and_end(rcd)
        self.bezier_helper()

    def recalc_start_and_end(self, rcd):
        self._start = self.get_data("output").iwidget.cb_handle_position - self._position
        self._end = self.get_data("input").iwidget.cb_handle_position - self._position

    def bezier_helper(self):
        if self._will_draw:
            self._will_draw = False
            if min(self._start.y, self._end.y) <= self._size.h and max(self._start.y, self._end.y) >= 0:
                if self._start.x <= self._end.x:
                    if min(self._start.x, self._end.x) <= self._size.w and max(self._start.x, self._end.x) >= 0:
                        self._will_draw = True
                        self._x_between1 = (self._start.x+self._end.x)/2.0
                        self._x_between2 = (self._start.x+self._end.x)/2.0
                else:
                    self._x_between1 = (3*self._start.x-self._end.x)/2.0
                    self._x_between2 = (3*self._end.x-self._start.x)/2.0
                    if min(self._x_between1, self._x_between2) <= self._size.w and max(self._x_between1, self._x_between2) >= 0:
                        self._will_draw = True

    def draw(self, cr):
        if self._will_draw:
            cr.set_source_rgba(self._color.r, self._color.g, self._color.b, self._color.a)
            cr.set_line_width(self._thickness)
            cr.move_to(self._start.x, self._start.y)
            cr.curve_to(
                self._x_between1, self._start.y, 
                self._x_between2, self._end.y, 
                self._end.x, self._end.y
            )
            cr.stroke()



class ArisingConnectionWidget(ConnectionWidget):
    def __init__(self, *, wdclass="arising_connection_widget", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
    
    def recalc_start_and_end(self, rcd):
        self._drawing_area = rcd["drawing_area"]
        
        if self._drawing_area.arising_connection is None:
            self._will_draw = False
            return
        
        if self._drawing_area.arising_connection.direction == "from_output":
            self._start = self._drawing_area.arising_connection.iwidget.cb_handle_position - self._position
            self._end = self._drawing_area.arising_connection.pixel_pos - self._position
        elif self._drawing_area.arising_connection.direction == "from_input":
            self._start = self._drawing_area.arising_connection.pixel_pos - self._position
            self._end = self._drawing_area.arising_connection.iwidget.cb_handle_position - self._position
        else:            
            #raise ValueError ("type must be one of 'from_input' or 'from_output'")
            self._will_draw = False


def _update_selection(self, event):
    if event.state & Gdk.ModifierType.SHIFT_MASK:
        if self._datasource.selected:
            self._datasource.deselect()
        else:
            self._datasource.select()
        event.da.graph_view.notify_selection_changed()
        event.da.queue_draw()
    else:                
        if not self._datasource.selected:
            event.da.graph.deselect_nodes()
            self._datasource.select()
            event.da.graph_view.notify_selection_changed()
            event.da.queue_draw()

def node_background_handle_event(self, event, relpos):
    if event.type == Gdk.EventType.BUTTON_PRESS:
        if event.button == 1:
            _update_selection(self, event)

            if not event.state & Gdk.ModifierType.SHIFT_MASK:
                self._drawing_area.add_event_grab(event_grabs.NodeDragEventGrab(
                    self._drawing_area, 
                    event,
                    event.da.graph.selected_nodes, 
                    self._datasource, 
                   ))
            return True

        if event.button == 3:
            if not self._datasource.selected:
                _update_selection(self, event)
            if self._drawing_area.graph_editable:
                event.da.graph_view.menu_Nodes.popup_at_pointer(event)
                return True

    return False

class NodeWidget(naui.widgets.SingleContainer):
    def __init__(self, *, wdclass="node_widget", **kwargs):
        title_area_background = naui.widgets.ColoredRect(wdclass="title_background")
        title_area_background.handle_event = partial(node_background_handle_event, self)
        title_area_label = naui.widgets.PaddingScaled(
            naui.widgets.Label(wdclass="title_label"),
            wdclass="title_padding"
          )
        title_area = naui.widgets.PaddingScaled(
            naui.widgets.Overlay([title_area_background, title_area_label]),
            wdclass="handle_padding"
          )
        
        iwidget_area_background = naui.widgets.BorderedRectScaled(
            naui.widgets.ColoredRect(wdclass="background"), 
            wdclass="border"
          )
        iwidget_area_background.handle_event = partial(node_background_handle_event, self)
        iwidget_area_list = naui.widgets.VerticalListDynamic(wdclass="widget_list")
        iwidget_area = naui.widgets.Overlay([
            naui.widgets.PaddingScaled(
                iwidget_area_background,
                wdclass="handle_padding"
              ), 
            iwidget_area_list
          ])
        
        child = naui.widgets.VerticalList([title_area, iwidget_area])
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("handle_radius", mutable.Mutable(3))

    def recalc_function(self, rcd):
        node_pos = self.get_data("position")
        handle_sensitivity_radius = self.get_data("handle_sensitivity_radius").value
        graph_rect = rcd["graph_rect"]
        unit_size = rcd["unit_size"].value
        scale = rcd["scale"].value
        required_size = self._child.get_required_size(rcd)
        
        self._drawing_area = rcd["drawing_area"]

        self._child_rect = mutable.Rect(0, 0, 0, 0)
        self._child_rect.x = math.floor((node_pos.x - graph_rect.x)*unit_size*scale)-math.ceil(handle_sensitivity_radius*scale)
        self._child_rect.y = math.floor((node_pos.y - graph_rect.y)*unit_size*scale)
        self._child_rect.w = required_size.w
        self._child_rect.h = required_size.h

        self._will_draw_child = True
        if (
            (self._child_rect.x > self._size.w) or 
            (self._child_rect.y > self._size.h) or 
            (self._child_rect.x + self._child_rect.w < 0) or 
            (self._child_rect.y + self._child_rect.h < 0)
           ):
            self._will_draw_child = False
        
        self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)

    def draw(self, cr):
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)


class IwidgetContainer(naui.widgets.SingleContainer):
    def __init__(self, *, wdclass="iwidget_container", **kwargs):
        super().__init__(None, wdclass=wdclass, **kwargs)
        self.default_data_update("handle_radius", mutable.Mutable(3))
        self.default_data_update("handle_sensitivity_radius", mutable.Mutable(6))
        self.default_data_update("border_thickness", mutable.Mutable(1))
        self.default_data_update("connection_thickness", mutable.Mutable(1))
        self.default_data_update("handle_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("handle_color_const", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("handle_border_color_const", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("handle_border_thickness_const", mutable.Mutable(1))

    def rebuild(self, new_datasource):
        self._datasource = new_datasource
        direction = self.get_data("iwidget_direction")
        iwidget_type = self.get_data("iwidget_type")
        self._draw_input = False
        self._draw_output = False
        self._draw_display = False
        if direction == "input":
            self.set_child(
                naui.widgets.PaddingScaled(
                    naui.widgets.AlignLeft(
                        iwidget_type()
                      )
                  )
              )
            self._draw_input = True
        elif direction == "output":
            self.set_child(
                naui.widgets.PaddingScaled(
                    naui.widgets.AlignRight(
                        iwidget_type()
                      )
                  )
              )
            self._draw_output = True
        elif direction == "display":
            self.set_child(
                naui.widgets.PaddingScaled(
                    naui.widgets.AlignLeft(
                        iwidget_type()
                      )
                  )
              )
            self._draw_display = True
        else:
            raise ValueError ("type must be one of 'input', 'ouput'")
        self._child.rebuild(new_datasource)

    def recalc_function(self, rcd):
        self._child.recalculate(self._size, self._position, rcd)

        self._draw_const = self.get_data("constness")

        if self._draw_input or self._draw_output:
            self._draw_circle = True

            unscaled_border_thickness = self.get_data("border_thickness").value
            scale = rcd["scale"].value
            border_thickness = int(unscaled_border_thickness*scale)
            if border_thickness == 0 and unscaled_border_thickness*scale > 0:
                border_thickness = 1
            
            unscaled_connection_thickness = self.get_data("connection_thickness").value
            scale = rcd["scale"].value
            connection_thickness = int(unscaled_connection_thickness*scale)
            if connection_thickness == 0 and unscaled_connection_thickness*scale > 0:
                connection_thickness = 1
            
            handle_radius = self.get_data("handle_radius").value
            handle_sensitivity_radius = self.get_data("handle_sensitivity_radius").value
            if self._draw_input:
                xc = math.ceil(handle_sensitivity_radius*scale) + border_thickness/2
            if self._draw_output:
                xc = self._size.w - math.ceil(handle_sensitivity_radius*scale) - border_thickness/2
            yc = math.floor(self._size.h/2)
            if connection_thickness % 2 == 1:
                yc += 0.5
            self._arc_params = (xc, yc, math.ceil(handle_radius*scale))
            self._handle_sensitivity_radius = math.ceil(handle_sensitivity_radius*scale)
            
            handle_position = self.get_data("handle_position")
            handle_position.x = self._position.x + xc
            handle_position.y = self._position.y + yc
            
            if self._draw_input or self._draw_output:
                self._handle_color = self.get_data("handle_color")
            if self._draw_const:
                self._handle_color = self.get_data("handle_color_const")
                self._handle_border_color = self.get_data("handle_border_color_const")
                self._handle_border_thickness = self.get_data("handle_border_thickness_const").value*scale
            
            self._drawing_area = rcd["drawing_area"]

    def draw(self, cr):
        self._child.draw(cr)
        if self._draw_input or self._draw_output:
            cr.move_to(self._arc_params[0]+self._arc_params[2], self._arc_params[1])
            cr.set_source_rgba(self._handle_color.r, self._handle_color.g, self._handle_color.b, self._handle_color.a)
            cr.arc(*self._arc_params, 0, 2*math.pi)
            if self._draw_const:
                cr.fill_preserve()
                cr.set_line_width(self._handle_border_thickness)
                cr.set_source_rgba(self._handle_border_color.r, self._handle_border_color.g, self._handle_border_color.b, self._handle_border_color.a)
                cr.stroke()
            else:
                cr.fill()

    def handle_event(self, event, relpos):
        if self._child.propagate_event(event):
            return True
        if self._draw_input or self._draw_output:
            handle_rect = mutable.Rect(
                self._arc_params[0]-self._handle_sensitivity_radius, 
                self._arc_params[1]-self._handle_sensitivity_radius, 
                self._handle_sensitivity_radius*2, 
                self._handle_sensitivity_radius*2
              )
            
            if handle_rect.contains(relpos):
                if event.type == "handle_connecting_drop":
                    if event.requested_direction == self._datasource.direction:
                        event.return_value = self._datasource
                        return True
                if event.type == Gdk.EventType.BUTTON_PRESS:
                    if event.button == 1:
                        if self._draw_output:
                            self._drawing_area.arising_connection = ArisingConnection(
                                "from_output", 
                                self._datasource, 
                                mutable.Position(event.x, event.y) - self._drawing_area.uibuilder._position, 
                                None
                              )
                        if self._draw_input:
                            element = self.get_data("element")
                            if not element.connected:
                                self._drawing_area.arising_connection = ArisingConnection(
                                    "from_input", 
                                    self._datasource, 
                                    mutable.Position(event.x, event.y) - self._drawing_area.uibuilder._position, 
                                    None
                                  )
                            else:
                                element.connection_hidden = True
                                self._drawing_area.rebuild_requested = True
                                self._drawing_area.arising_connection = ArisingConnection(
                                    "from_output", 
                                    element.source.iwidget, 
                                    mutable.Position(event.x, event.y) - self._drawing_area.uibuilder._position, 
                                    self._datasource
                                  )
                        self._drawing_area.add_event_grab(event_grabs.HandleConnectingEventGrab(
                            self._drawing_area, 
                            event
                          ))
                        return True
            return False
