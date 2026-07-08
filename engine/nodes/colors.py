from engine import values
from common import util
from engine.base_node import BaseNode
from common import model


class CombineRgbNode(model.nodes.CombineRgbNode, BaseNode):
    def function(self, instance, fn_context):
        red = instance.get_input(0, fn_context).value
        green = instance.get_input(1, fn_context).value
        blue = instance.get_input(2, fn_context).value
        instance.set_output(0, fn_context, values.RGBColor(red, green, blue))

    def collect_operations_for_instance(self, prog, instance):
        red = instance.inputs[0].get_nsvm_bundle(prog).value
        green = instance.inputs[1].get_nsvm_bundle(prog).value
        blue = instance.inputs[2].get_nsvm_bundle(prog).value
        instance.outputs[0].set_nsvm_bundle(prog, values.RGBColor.wbundle(red, green, blue))


class SplitRgbNode(model.nodes.SplitRgbNode, BaseNode):
    def function(self, instance, fn_context):
        red = instance.get_input(0, fn_context).red
        green = instance.get_input(0, fn_context).green
        blue = instance.get_input(0, fn_context).blue
        instance.set_output(0, fn_context, values.Float(red))
        instance.set_output(1, fn_context, values.Float(green))
        instance.set_output(2, fn_context, values.Float(blue))

    def collect_operations_for_instance(self, prog, instance):
        color = instance.inputs[0].get_nsvm_bundle(prog)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(color.red))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(color.green))
        instance.outputs[2].set_nsvm_bundle(prog, values.Float.wbundle(color.blue))


class CombineHsvNode(model.nodes.CombineHsvNode, BaseNode):
    def function(self, instance, fn_context):
        hue = instance.get_input(0, fn_context).value
        saturation = instance.get_input(1, fn_context).value
        value = instance.get_input(2, fn_context).value

        red, green, blue = util.hsv_to_rgb(hue, saturation, value)

        instance.set_output(0, fn_context, values.RGBColor(red, green, blue))

    def collect_operations_for_instance(self, prog, instance):
        hue = instance.inputs[0].get_nsvm_bundle(prog).value
        saturation = instance.inputs[1].get_nsvm_bundle(prog).value
        value = instance.inputs[2].get_nsvm_bundle(prog).value

        red = prog.hsvToRed(hue, saturation, value)
        green = prog.hsvToGreen(hue, saturation, value)
        blue = prog.hsvToBlue(hue, saturation, value)

        instance.outputs[0].set_nsvm_bundle(prog, values.RGBColor.wbundle(red, green, blue))


class SplitHsvNode(model.nodes.SplitHsvNode, BaseNode):
    def function(self, instance, fn_context):
        red = instance.get_input(0, fn_context).red
        green = instance.get_input(0, fn_context).green
        blue = instance.get_input(0, fn_context).blue

        hue, saturation, value = util.rgb_to_hsv(red, green, blue)

        instance.set_output(0, fn_context, values.Float(hue))
        instance.set_output(1, fn_context, values.Float(saturation))
        instance.set_output(2, fn_context, values.Float(value))

    def collect_operations_for_instance(self, prog, instance):
        color = instance.inputs[0].get_nsvm_bundle(prog)
        hue = prog.rgbToHue(color.red, color.green, color.blue)
        saturation = prog.rgbToSaturation(color.red, color.green, color.blue)
        value = prog.rgbToValue(color.red, color.green, color.blue)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(hue))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(saturation))
        instance.outputs[2].set_nsvm_bundle(prog, values.Float.wbundle(value))


class MixColorsNode(model.nodes.MixColorsNode, BaseNode):
    def function(self, instance, fn_context):
        factor = instance.get_input(0, fn_context).value
        color1 = instance.get_input(1, fn_context)
        color2 = instance.get_input(2, fn_context)

        inv_factor = 1.0-factor
        red = color1.red*inv_factor + color2.red*factor
        green = color1.green*inv_factor + color2.green*factor
        blue = color1.blue*inv_factor + color2.blue*factor

        instance.set_output(0, fn_context, values.RGBColor(red, green, blue))

    def collect_operations_for_instance(self, prog, instance):
        factor = instance.inputs[0].get_nsvm_bundle(prog).value
        color1 = instance.inputs[1].get_nsvm_bundle(prog)
        color2 = instance.inputs[2].get_nsvm_bundle(prog)

        inv_factor = prog.subDouble(prog.load_double_constant(1.0), factor)
        red = color1.red*inv_factor + color2.red*factor
        green = color1.green*inv_factor + color2.green*factor
        blue = color1.blue*inv_factor + color2.blue*factor

        instance.outputs[0].set_nsvm_bundle(prog, values.RGBColor.wbundle(red, green, blue))
