from common import mutable

graph_background_color = mutable.Color(34.0/255.0, 34.0/255.0, 34.0/255.0, 1.0)
graph_fraction_line_color = mutable.Color(26.0/255.0, 26.0/255.0, 26.0/255.0, 1.0)
graph_unit_line_color = mutable.Color(17.0/255.0, 17.0/255.0, 17.0/255.0, 1.0)
graph_axis_color = mutable.Color(4.0/255.0, 4.0/255.0, 4.0/255.0, 1.0)
graph_divisions = mutable.Mutable(5)

node_border_color = mutable.Color(221.0/255.0, 221.0/255.0, 221.0/255.0, 1.0)
node_border_color_selected = mutable.Color(221.0/255.0, 221.0/255.0, 100.0/255.0, 1.0)
node_border_color_error = mutable.Color(221.0/255.0, 40.0/255.0, 40.0/255.0, 1.0)
node_border_color_error_selected = mutable.Color(221.0/255.0, 100.0/255.0, 100.0/255.0, 1.0)
node_background_color = mutable.Color(85.0/255.0, 85.0/255.0, 85.0/255.0, 0.95)
node_title_text_color = mutable.Color(68.0/255.0, 68.0/255.0, 68.0/255.0, 1)
node_title_font_size = mutable.Mutable(12)
node_title_padding = mutable.Padding(3, 3, 2, 1)
node_handle_radius = mutable.Mutable(3)
node_handle_sensitivity_radius = mutable.Mutable(6)
node_handle_padding = mutable.Padding(node_handle_sensitivity_radius.value, node_handle_sensitivity_radius.value, 0, 0)
node_border_thickness = mutable.Mutable(1)

connection_color = node_border_color
connection_color_error = mutable.Color(1.0, 0.0, 0.0, 1.0)
connection_thickness = mutable.Mutable(1)
connection_thickness_error = mutable.Mutable(2)

iwidget_handle_color = node_border_color
iwidget_handle_color_const = node_title_text_color
iwidget_handle_border_color_const = node_border_color
iwidget_handle_border_thickness_const = mutable.Mutable(1)
iwidget_padding_left_align = mutable.Padding(
    2 + node_handle_radius.value + node_handle_sensitivity_radius.value,
    12 + node_handle_radius.value + node_handle_sensitivity_radius.value,
    2,
    0.5
)
iwidget_padding_right_align = mutable.Padding(
    12 + node_handle_radius.value + node_handle_sensitivity_radius.value,
    2 + node_handle_radius.value + node_handle_sensitivity_radius.value,
    2,
    0.5
)

iwidget_default_font_size = mutable.Mutable(12)
iwidget_default_text_color = node_border_color
iwidget_settable_text_color = node_border_color_selected
iwidget_default_border_color = node_border_color
iwidget_default_border_thickness = node_border_thickness
iwidget_default_label_padding = mutable.Padding(2, 2, 1, 0.5)

color_viewer_padding = mutable.Padding(1, 1, 1, 2)
color_viewer_size = mutable.Size(20, 20)

static_color_value_padding = mutable.Padding(0, 0, 1, 1)
static_color_value_size = mutable.Size(12, 12)

color_widget_border_color = mutable.Color(0.0, 0.0, 0.0, 1.0)
color_widget_border_thickness = mutable.Mutable(0.5)

color_widget_handle_border_color = mutable.Color(0.0, 0.0, 0.0, 1.0)
color_widget_handle_border_thickness = mutable.Mutable(0.5)
color_widget_handle_radius = mutable.Mutable(4)
color_widget_handle_background_color = mutable.Color(1.0, 1.0, 1.0, 0.8)

color_widget_hue_saturation_circle_padding = mutable.Padding(5, 5, 5, 5)
color_widget_value_slider_padding = mutable.Padding(5, 5, 5, 5)

color_widget_hue_saturation_circle_minimum_size = mutable.Size(100, 100)
color_widget_value_slider_minimum_size = mutable.Size(15, 100)
