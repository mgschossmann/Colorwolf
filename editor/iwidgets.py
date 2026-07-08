from editor import uiconstants
from common import mutable
from editor import naui

class BaseIwidget():
    @property
    def constness(self):
        if self.direction == "input":
            return self.element.requires_const
        if self.direction == "output":
            return self.element.displayed_constness
        if self.direction == "display":
            return False
        raise RuntimeError("self.direction must be \"input\" or \"output\"")

    def __init__(self, direction, element, constness):
        self.direction = direction
        self.element = element

        self.cb_handle_position = mutable.Position(0, 0)
        
        self.padding = uiconstants.iwidget_padding_left_align
        if direction == "output":
            self.padding = uiconstants.iwidget_padding_right_align
        self.iwc_handle_radius = uiconstants.node_handle_radius
        self.iwc_border_thickness = uiconstants.node_border_thickness
        self.iwc_connection_thickness = uiconstants.connection_thickness
        self.iwc_handle_color = uiconstants.iwidget_handle_color
        self.iwc_handle_color_const = uiconstants.iwidget_handle_color_const
        self.iwc_handle_border_color_const = uiconstants.iwidget_handle_border_color_const
        self.iwc_handle_border_thickness_const = uiconstants.iwidget_handle_border_thickness_const
        self._dsinfo = {
            "iwidget_container.iwidget_type": "iwidget_type",
            "iwidget_container.element": "element",
            "iwidget_container.iwidget_direction": "direction",
            "iwidget_container.constness": "constness",
            "iwidget_container.handle_radius": "iwc_handle_radius",
            "iwidget_container.border_thickness": "iwc_border_thickness",
            "iwidget_container.connection_thickness": "iwc_connection_thickness",
            "iwidget_container.handle_color": "iwc_handle_color",
            "iwidget_container.handle_color_const": "iwc_handle_color_const",
            "iwidget_container.handle_border_color_const": "iwc_handle_border_color_const",
            "iwidget_container.handle_border_thickness_const": "iwc_handle_border_thickness_const",
            "iwidget_container.handle_position": "cb_handle_position",
            "padding_scaled.child_padding": "padding"
          }

class LabelIwidget(BaseIwidget):
    @property
    def text(self):
        if self.direction == "display":
            return self.element.text
        return self.element.title

    def __init__(self, direction, element, constness):
        super().__init__(direction, element, constness)
        self.iwidget_type = naui.widgets.Label
        
        self.font_size = uiconstants.iwidget_default_font_size

        if self.direction == "input" and not self.element.connected:
            self.text_color = uiconstants.iwidget_settable_text_color
        else:
            self.text_color = uiconstants.iwidget_default_text_color
        
        self._dsinfo.update({
            "label.text": "text",
            "label.font_size": "font_size",
            "label.color": "text_color"
        })

class LabelWithTextualValueIwidget(LabelIwidget):
    @property
    def text(self):
        return mutable.Mutable(self.element.title.value + ": " + str(self.element.value))

class LabelWithColorValueIwidget(BaseIwidget):
    @property
    def text(self):
        return mutable.Mutable(self.element.title.value + ": ")

    @property
    def color(self):
        return mutable.Color(self.element.value.red, self.element.value.green, self.element.value.blue, 1.0)

    def __init__(self, direction, element, constness):
        super().__init__(direction, element, constness)
        self.iwidget_type = lambda : naui.widgets.HorizontalList(
            children=[
                naui.widgets.Label(),
                naui.widgets.PaddingScaled(
                    naui.widgets.MinimumSizeScaled(
                        naui.widgets.ColoredRect()
                ), wdclass="color_display_padding_scaled")
            ]
        )
        
        self.font_size = uiconstants.iwidget_default_font_size

        if self.direction == "input" and not self.element.connected:
            self.text_color = uiconstants.iwidget_settable_text_color
        else:
            self.text_color = uiconstants.iwidget_default_text_color

        self.color_display_padding_scaled = uiconstants.static_color_value_padding
        self.size = uiconstants.static_color_value_size
        
        self._dsinfo.update({
            "label.text": "text",
            "label.font_size": "font_size",
            "label.color": "text_color",
            "colored_rect.color": "color",
            "color_display_padding_scaled.child_padding": "color_display_padding_scaled",
            "minimum_size.size": "size"
        })

class ColorDisplayIwidget(BaseIwidget):
    class _ColorWrapper:
        def __init__(self, color):
            self.color = color
            self.padding = uiconstants.color_viewer_padding
            self.size = uiconstants.color_viewer_size
            self._dsinfo = {
                "colored_circle.color": "color",
                "padding_scaled.child_padding": "padding",
                "minimum_size.size": "size"
            }

    @property
    def color_wrappers(self):
        return [self._ColorWrapper(color) for color in self.element.colors]

    def __init__(self, direction, element, constness):
        super().__init__(direction, element, constness)
        self.iwidget_type = naui.widgets.HorizontalListDynamic
        self.list_child_type = lambda: naui.widgets.PaddingScaled(
            naui.widgets.MinimumSizeScaled(
                naui.widgets.ColoredCircle()
            )
        )
                
        self._dsinfo.update({
            "horizontal_list_dynamic.child_type": "list_child_type",
            "horizontal_list_dynamic.child_list": "color_wrappers",
        })
