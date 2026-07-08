from . import datatypes

class Message:
    def __init__(self, address_pattern, arguments):
        self.address_pattern = address_pattern
        self.arguments = arguments

    def _generateTypeTagString(self):
        result = ","
        for arg in self.arguments:
            result += arg.typeTag
        return result

    def toBuffer(self):
        buf = datatypes.String(self.address_pattern).toBuffer()
        buf += datatypes.String(self._generateTypeTagString()).toBuffer()
        for arg in self.arguments:
            buf += arg.toBuffer()
        return buf

    @staticmethod
    def fromBuffer(buf):
        address_pattern, buf_remain = datatypes.String.fromBuffer(buf)
        if address_pattern is None:
            return None, buf
        typeTagString, buf_remain = datatypes.String.fromBuffer(buf_remain)
        if typeTagString is None:
            return None, buf

        if len(typeTagString.value) == 0:
            return None, buf
        
        if typeTagString.value[0] != ",":
            return None, buf

        arguments = []

        for tag in typeTagString.value[1:]:
            if tag not in datatypes.allTypesByTag.keys():
                return None, buf
            val, buf_remain = datatypes.allTypesByTag[tag].fromBuffer(buf_remain)
            if val is None:
                return None, buf
            arguments.append(val)

        return Message(address_pattern.value, arguments), buf_remain

    def pretty(self):
        result = "Message:\n"
        result += "  Address Pattern: " + repr(self.address_pattern) + "\n"
        result += "  Type Tag String: " + repr(self._generateTypeTagString()) + "\n"
        result += "  Arguments:\n"
        for arg in self.arguments:
            result += "    " + arg.__class__.__name__ + ": " + repr(arg.value) + "\n"
        return result

    def __repr__(self):
        return self.pretty()
