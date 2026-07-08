import math

from gi.repository import Gdk
import cairo

from editor.naui.widget import Widget
from common import mutable
from editor import naui

from common import util

from .. import event_grabs


class HandleDragEventGrab(event_grabs.EventGrab):
    def __init__(self, hueAndSaturationCircle, event=None):
        super().__init__()
        self.hueAndSaturationCircle = hueAndSaturationCircle
        self.button = 1
        if event is not None:
            self.button = event.button
            relpos = mutable.Position(event.x, event.y) - self.hueAndSaturationCircle._position
            self.hueAndSaturationCircle.handle_moved(relpos)

    def _forward_event(self, event):
        relpos = mutable.Position(event.x, event.y) - self.hueAndSaturationCircle._position
        self.hueAndSaturationCircle.handle_moved(relpos)
            
    def handle_event(self, event):
        if event.type == Gdk.EventType.SCROLL: # allow concurrent scrolling
            return False
        if event.type == Gdk.EventType.MOTION_NOTIFY:
            if event.state & event_grabs.button_masks[self.button] == event_grabs.button_masks[self.button]:
                self._forward_event(event)
                return True
        if event.type == Gdk.EventType.BUTTON_RELEASE:
            if event.button == self.button:
                self.destroy()
                self._forward_event(event)
                return True
        if event.type == Gdk.EventType.BUTTON_PRESS:
            return True
        return True # consume other events


class HueAndSaturationCircle(Widget):

    mesh_pattern = None

    # bezier approximation for 6 segments
    c = 8/3 - 4/3 * math.sqrt(3)

    sine_values = [
        0,                  #   0 degrees
        math.sqrt(3)/2,     #  60 degrees
        math.sqrt(3)/2,     # 120 degrees
        0,                  # 180 degrees
        -math.sqrt(3)/2,    # 240 degrees
        -math.sqrt(3)/2     # 300 degrees
    ]

    cosine_values = [
        1,                  #   0 degrees
        1/2,                #  60 degrees
        -1/2,               # 120 degrees
        -1,                 # 180 degrees
        -1/2,               # 240 degrees
        1/2                 # 300 degrees
    ]

    rgb_values = [
        (1, 0, 0),          #   0 degrees
        (1, 1, 0),          #  60 degrees
        (0, 1, 0),          # 120 degrees
        (0, 1, 1),          # 180 degrees
        (0, 0, 1),          # 240 degrees
        (1, 0, 1)           # 300 degrees
    ]

    def __init__(self, *, wdclass="hue_saturaton_circle", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("border_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("border_thickness", mutable.Mutable(1))

        self.default_data_update("handle_border_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("handle_border_thickness", mutable.Mutable(1))
        self.default_data_update("handle_radius", mutable.Mutable(4))
        self.default_data_update("handle_background_color", mutable.Color(1.0, 1.0, 1.0, 1.0))

        self.default_data_update("hue", 0)
        self.default_data_update("saturation", 0)
        self.default_data_update("value", 0)
        self.default_data_update("set_hsv", lambda *args, **kwargs: None)


    def _build_pattern(self):
        mp = cairo.MeshPattern()

        for start_index in range(0, 6):
            # format: position, color
            [p1, p2] = [(self.cosine_values[i%6], self.sine_values[i%6]) for i in range(start_index, start_index+2)]
            [c1, c2] = [self.rgb_values[i%6] for i in range(start_index, start_index+2)]

            mp.begin_patch()
            mp.move_to(0, 0)
            mp.line_to(*p1)
            mp.curve_to(p1[0] - self.c*p1[1], p1[1] + self.c*p1[0], p2[0] + self.c*p2[1], p2[1] - self.c*p2[0], *p2)
            mp.line_to(0, 0)
            mp.set_corner_color_rgb(0, *c1)
            mp.set_corner_color_rgb(1, *c1)
            mp.set_corner_color_rgb(2, *c2)
            mp.set_corner_color_rgb(3, *c2)
            mp.end_patch()
        return mp

    def draw(self, cr):
        if self._size.w != 0 and self._size.h != 0:
            cr.save()
            cr.scale(self._size.w, -self._size.h)
            cr.translate(0.5, -0.5)

            if not self.__class__.mesh_pattern:
                self.__class__.mesh_pattern = self._build_pattern()

            cr.arc(0, 0, 0.5, 0, 2*math.pi)
            cr.set_source(self.__class__.mesh_pattern)
            cr.fill_preserve()

            rg = cairo.RadialGradient(0, 0, 0, 0, 0, 0.5)
            rg.add_color_stop_rgba(0, 1, 1, 1, 1)
            rg.add_color_stop_rgba(1, 1, 1, 1, 0)
            cr.set_source(rg)
            cr.fill_preserve()
            cr.set_source_rgba(0.0, 0.0, 0.0, 1-self._value)
            cr.fill_preserve()
            cr.set_source_rgba(
                self._border_color.r,
                self._border_color.g,
                self._border_color.b,
                self._border_color.a
            )
            cr.set_line_width(self._border_thickness*2/(self._size.w + self._size.h))
            cr.stroke()

            handle_angle = self._hue*(math.pi/180)
            handle_distance = min(1, max(0, self._saturation))

            handle_x = math.cos(handle_angle)*handle_distance
            handle_y = math.sin(handle_angle)*handle_distance
            

            cr.arc(handle_x*0.5, handle_y*0.5, self._handle_radius*2/(self._size.w + self._size.h), 0, 2*math.pi)
            cr.set_source_rgba(
                self._handle_background_color.r,
                self._handle_background_color.g,
                self._handle_background_color.b,
                self._handle_background_color.a
            )
            cr.fill_preserve()
            cr.set_source_rgba(
                self._handle_border_color.r,
                self._handle_border_color.g,
                self._handle_border_color.b,
                self._handle_border_color.a
            )
            cr.set_line_width(self._handle_border_thickness*2/(self._size.w + self._size.h))
            cr.stroke()

            
            cr.restore()

    def recalc_function(self, rcd):
        self._border_color = self.get_data("border_color")
        self._border_thickness = self.get_data("border_thickness").value*rcd["scale"].value
        
        self._handle_border_color = self.get_data("handle_border_color")
        self._handle_border_thickness = self.get_data("handle_border_thickness").value*rcd["scale"].value
        self._handle_radius = self.get_data("handle_radius").value*rcd["scale"].value
        self._handle_background_color = self.get_data("handle_background_color")

        self._hue = self.get_data("hue")
        self._saturation = self.get_data("saturation")
        self._value = self.get_data("value")

        self._drawing_area = rcd["drawing_area"]


    def handle_moved(self, relpos):
        x = 2*(relpos.x / self._size.w)-1
        y = -2*(relpos.y / self._size.h)+1
        
        distance = (x**2+y**2)**0.5
        saturation = min(1, distance)
        
        angle = math.atan2(y, x)
        hue = (angle*(180/math.pi)) % 360
        
        self.get_data("set_hsv")(hue=hue, saturation=saturation)

    def handle_event(self, event, relpos):
        x = 2*(relpos.x / self._size.w)-1
        y = -2*(relpos.y / self._size.h)+1
        
        if event.type == Gdk.EventType.BUTTON_PRESS:
            if event.button == 1:
                distance = (x**2+y**2)**0.5
                if distance > 1:
                    return False

                self._drawing_area.add_event_grab(HandleDragEventGrab(self, event))
                return True

        return False





class ValueSlider(Widget):
    def __init__(self, *, wdclass="value_slider", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("border_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("border_thickness", mutable.Mutable(1))

        self.default_data_update("handle_border_color", mutable.Color(0.0, 0.0, 0.0, 1.0))
        self.default_data_update("handle_border_thickness", mutable.Mutable(1))
        self.default_data_update("handle_radius", mutable.Mutable(4))
        self.default_data_update("handle_background_color", mutable.Color(1.0, 1.0, 1.0, 1.0))

        self.default_data_update("hue", 0)
        self.default_data_update("saturation", 0)
        self.default_data_update("value", 0)
        self.default_data_update("set_hsv", lambda *args, **kwargs: None)

    def draw(self, cr):
        full_value_red, full_value_green, full_value_blue = util.hsv_to_rgb(self._hue, self._saturation, 1.0)

        lg = cairo.LinearGradient(0, self._size.h, 0, 0)
        lg.add_color_stop_rgba(0, 0, 0, 0, 1)
        lg.add_color_stop_rgba(1, full_value_red, full_value_green, full_value_blue, 1)
        cr.set_source(lg)
        cr.rectangle(0.5, 0.5, self._size.w-1, self._size.h-1)
        cr.fill_preserve()
        cr.set_source_rgba(
            self._border_color.r,
            self._border_color.g,
            self._border_color.b,
            self._border_color.a
        )
        cr.set_line_width(math.ceil(self._border_thickness))
        cr.stroke()

        handle_x = self._size.w/2
        handle_y = (1-self._value)*self._size.h

        
        cr.arc(handle_x, handle_y, self._handle_radius, 0, 2*math.pi)
        cr.set_source_rgba(
            self._handle_background_color.r,
            self._handle_background_color.g,
            self._handle_background_color.b,
            self._handle_background_color.a
        )
        cr.fill_preserve()
        cr.set_source_rgba(
            self._handle_border_color.r,
            self._handle_border_color.g,
            self._handle_border_color.b,
            self._handle_border_color.a
        )
        cr.set_line_width(self._handle_border_thickness)
        cr.stroke()

    def recalc_function(self, rcd):
        self._border_color = self.get_data("border_color")
        self._border_thickness = self.get_data("border_thickness").value*rcd["scale"].value
        
        self._handle_border_color = self.get_data("handle_border_color")
        self._handle_border_thickness = self.get_data("handle_border_thickness").value*rcd["scale"].value
        self._handle_radius = self.get_data("handle_radius").value*rcd["scale"].value
        self._handle_background_color = self.get_data("handle_background_color")

        self._hue = self.get_data("hue")
        self._saturation = self.get_data("saturation")
        self._value = self.get_data("value")

        self._drawing_area = rcd["drawing_area"]


    def handle_moved(self, relpos):
        value = max(0, min(1, 1-(relpos.y / self._size.h)))
        self.get_data("set_hsv")(value=value)

    def handle_event(self, event, relpos):        
        if event.type == Gdk.EventType.BUTTON_PRESS:
            if event.button == 1:
                self._drawing_area.add_event_grab(HandleDragEventGrab(self, event))
                return True

        return False

class HSVChooser(naui.widgets.Multi1DContainer):
    def __init__(self, *, wdclass="hsv_chooser", **kwargs):

        self.hue_and_saturation_circle = naui.widgets.Padding(
            naui.widgets.MinimumSize(
                HueAndSaturationCircle(),
                wdclass = "hue_saturation_circle_minimum_size"
            ),
            wdclass = "hue_saturation_circle_padding"
        )
        self.value_slider = naui.widgets.Padding(
            naui.widgets.MinimumSize(
                ValueSlider(),
                wdclass = "value_slider_minimum_size"
            ),
            wdclass = "value_slider_padding"
        )

        super().__init__([self.hue_and_saturation_circle, self.value_slider], wdclass=wdclass, **kwargs)

    def draw(self, cr):
        self.draw_child(self._hs_circle_rect, cr, self.hue_and_saturation_circle)
        self.draw_child(self._v_slider_rect, cr, self.value_slider)
        

    # centers the widgets horizontally and vertically, prevents that the circle gets elliptic
    def recalc_function(self, rcd):
        slider_req_size = self.value_slider.get_required_size(rcd)

        height = min(self._size.h, self._size.w - slider_req_size.w)
        width = height + slider_req_size.w

        left_padding = math.floor((self._size.w - width) / 2)
        top_padding = math.floor((self._size.h - height) / 2)

        hs_circle_position = mutable.Position(left_padding, top_padding)
        hs_circle_size = mutable.Size(height, height)
        v_slider_position = mutable.Position(left_padding + height, top_padding)
        v_slider_size = mutable.Size(slider_req_size.w, height)

        self._hs_circle_rect = mutable.Rect.from_pos_and_size(hs_circle_position, hs_circle_size)
        self._v_slider_rect = mutable.Rect.from_pos_and_size(v_slider_position, v_slider_size)

        self.hue_and_saturation_circle.recalculate(hs_circle_size, hs_circle_position, rcd)
        self.value_slider.recalculate(v_slider_size, v_slider_position, rcd)

    def get_required_size(self, rcd):
        circle_req_size = self.hue_and_saturation_circle.get_required_size(rcd)
        slider_req_size = self.value_slider.get_required_size(rcd)
        
        height = max(circle_req_size.w, circle_req_size.h, slider_req_size.h)

        return mutable.Size(height + slider_req_size.w, height)
