from editor import uiconstants
from common import util

class ColorChooserState():
    def __init__(self):

        self.callback = None
        
        self.hue = 0
        self.saturation = 0
        self.value = 0

        self.red = 0
        self.green = 0
        self.blue = 0
        self.alpha = 1.0

        self.gtk_widget = None
        
        self._border_color = uiconstants.color_widget_border_color
        self._border_thickness = uiconstants.color_widget_border_thickness
        
        self._handle_border_color = uiconstants.color_widget_handle_border_color
        self._handle_border_thickness = uiconstants.color_widget_handle_border_thickness
        self._handle_radius = uiconstants.color_widget_handle_radius
        self._handle_background_color = uiconstants.color_widget_handle_background_color

        self._hue_saturation_circle_padding = uiconstants.color_widget_hue_saturation_circle_padding
        self._value_slider_padding = uiconstants.color_widget_value_slider_padding

        self._hue_saturation_circle_minimum_size = uiconstants.color_widget_hue_saturation_circle_minimum_size
        self._value_slider_minimum_size = uiconstants.color_widget_value_slider_minimum_size

        self._dsinfo = {
            "hue_saturaton_circle.border_thickness": "_border_thickness",
            "hue_saturaton_circle.border_color": "_border_color",

            "hue_saturaton_circle.handle_border_thickness": "_handle_border_thickness",
            "hue_saturaton_circle.handle_border_color": "_handle_border_color",
            "hue_saturaton_circle.handle_radius": "_handle_radius",
            "hue_saturaton_circle.handle_background_color": "_handle_background_color",

            "hue_saturaton_circle.hue": "hue",
            "hue_saturaton_circle.saturation": "saturation",
            "hue_saturaton_circle.value": "value",
            "hue_saturaton_circle.set_hsv": "set_hsv",   # callback

            "value_slider.border_thickness": "_border_thickness",
            "value_slider.border_color": "_border_color",

            "value_slider.handle_border_thickness": "_handle_border_thickness",
            "value_slider.handle_border_color": "_handle_border_color",
            "value_slider.handle_radius": "_handle_radius",
            "value_slider.handle_background_color": "_handle_background_color",

            "value_slider.hue": "hue",
            "value_slider.saturation": "saturation",
            "value_slider.value": "value",
            "value_slider.set_hsv": "set_hsv",      # callback

            "hue_saturation_circle_padding.child_padding": "_hue_saturation_circle_padding",
            "value_slider_padding.child_padding": "_value_slider_padding",

            "hue_saturation_circle_minimum_size.size": "_hue_saturation_circle_minimum_size",
            "value_slider_minimum_size.size": "_value_slider_minimum_size",
            "transparent_content.alpha": "alpha"

        }

    # arguments that are not provided will not get changed if possible
    def set_hsv(self, *, hue=None, saturation=None, value=None):
        if hue is not None:
            self.hue = hue
        if saturation is not None:
            self.saturation = saturation
        if value is not None:
            self.value = value

        self.red, self.green, self.blue = util.hsv_to_rgb(self.hue, self.saturation, self.value)

        if self.callback is not None:
            self.callback(self)

        if self.gtk_widget is not None:
            self.gtk_widget.queue_draw()

    # arguments that are not provided will not get changed if possible
    def set_rgb(self, *, red=None, green=None, blue=None, preferred_hue=None, preferred_saturation=None):
        if red is not None:
            self.red = red
        if green is not None:
            self.green = green
        if blue is not None:
            self.blue = blue

        if preferred_hue is None:
            preferred_hue = self.hue
        if preferred_saturation is None:
            preferred_saturation = self.saturation

        self.hue, self.saturation, self.value = util.rgb_to_hsv(self.red, self.green, self.blue, preferred_hue, preferred_saturation)

        if self.callback is not None:
            self.callback(self)

        if self.gtk_widget is not None:
            self.gtk_widget.queue_draw()

    def set_sensitivity(self, sensitivity):
        self.alpha = 1.0 if sensitivity else 0.5

    def set_gtk_widget(self, gtk_widget):
        self.gtk_widget = gtk_widget

    def set_callback(self, callback):
        self.callback = callback
