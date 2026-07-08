from editor.base_node import BaseNode
from common import model
from editor import values
from common.model.values import DatatypeId


class NumberViewerNode(model.nodes.NumberViewerNode, BaseNode):
    def initialize(self):
        super().initialize()
        self.add_text_display("numbers", "")

    def update_displays(self, graph_instance, feedback_buffer=None):
        new_text = ""
        if graph_instance in self.feedbacks[0].compilation_feedback:
            compilation_feedback = self.feedbacks[0].compilation_feedback[graph_instance]
            constness, multiplicity, datatype_id, serialized_values = compilation_feedback
            if constness and feedback_buffer is None or not constness and feedback_buffer is not None:
                datatype = values.all_datatypes_by_id[datatype_id]
                if constness:
                    assert len(serialized_values) == multiplicity
                    variables_map = {v.variable_id: v for v in self.graph.pipeline.variables}
                    deserialized_values = [datatype.from_description(sv, variables_map=variables_map) for sv in serialized_values]
                else:
                    bases = serialized_values
                    deserialized_values = datatype.from_feedback_buffer(bases, feedback_buffer, multiplicity)

                if datatype_id in [DatatypeId.BOOLEAN, DatatypeId.INTEGER, DatatypeId.FLOAT]:
                    new_text = ", ".join([str(value.value) for value in deserialized_values])
                elif datatype_id == DatatypeId.VECTOR_2D:
                    new_text = ", ".join([f"({value.x}, {value.y})" for value in deserialized_values])
                elif datatype_id == DatatypeId.VECTOR_3D:
                    new_text = ", ".join([f"({value.x}, {value.y}, {value.z})" for value in deserialized_values])

        if new_text == self.displays[0].text.value:
            return False
        self.displays[0].set_text(new_text)
        return True

    def update_static_displays(self, graph_instance):
        return self.update_displays(graph_instance)

    def update_dynamic_displays(self, graph_instance, feedback_buffers):
        return self.update_displays(graph_instance, feedback_buffers)

    def contains_static_displays(self, graph_instance):
        return self.feedbacks[0].get_constness(graph_instance)

    def contains_dynamic_displays(self, graph_instance):
        return not self.feedbacks[0].get_constness(graph_instance)


class ColorViewerNode(model.nodes.ColorViewerNode, BaseNode):
    def initialize(self):
        super().initialize()
        self.add_color_display("colors", [])

    def update_displays(self, graph_instance, feedback_buffer=None):
        new_colors = []
        if graph_instance in self.feedbacks[0].compilation_feedback:
            compilation_feedback = self.feedbacks[0].compilation_feedback[graph_instance]
            constness, multiplicity, datatype_id, serialized_values = compilation_feedback
            if datatype_id == DatatypeId.RGB_COLOR:
                if constness and feedback_buffer is None:
                    assert len(serialized_values) == multiplicity
                    new_colors = [values.RGBColor.from_description(sv) for sv in serialized_values]
                elif not constness and feedback_buffer is not None:
                    bases = serialized_values
                    new_colors = values.RGBColor.from_feedback_buffer(bases, feedback_buffer, multiplicity)

        if tuple((c.red, c.green, c.blue) for c in new_colors) == tuple((c.r, c.g, c.b) for c in self.displays[0].colors):
            return False
        self.displays[0].set_colors(new_colors)
        return True

    def update_static_displays(self, graph_instance):
        return self.update_displays(graph_instance)

    def update_dynamic_displays(self, graph_instance, feedback_buffers):
        return self.update_displays(graph_instance, feedback_buffers)

    def contains_static_displays(self, graph_instance):
        return self.feedbacks[0].get_constness(graph_instance)

    def contains_dynamic_displays(self, graph_instance):
        return not self.feedbacks[0].get_constness(graph_instance)

class TypeViewerNode(model.nodes.TypeViewerNode, BaseNode):
    def initialize(self):
        super().initialize()
        self.add_text_display("type", "")

    def update_static_displays(self, graph_instance):
        new_text = ""
        if graph_instance in self.inputs[0].compilation_feedback:
            compilation_feedback = self.inputs[0].compilation_feedback[graph_instance]
            constness, multiplicity, datatype_id = compilation_feedback

            new_text = values.all_datatypes_by_id[datatype_id].name
            new_text += " * " + str(multiplicity)
            if constness:
                new_text += " (constant)"

        if new_text == self.displays[0].text.value:
            return False
        self.displays[0].set_text(new_text)
        return True

    def contains_static_displays(self, graph_instance):
        return True