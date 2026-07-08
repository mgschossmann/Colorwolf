import struct as _struct

class AtomicType:
    pass


class Int32(AtomicType):
    typeTag = 'i'

    def __init__(self, value=0):
        self.value = value

    def toBuffer(self):
        return _struct.pack(">l", self.value)

    @staticmethod
    def fromBuffer(buf):
        self = Int32(0)
        required_buffer_length = _struct.calcsize(">l")
        if len(buf) < required_buffer_length:
            return None, buf
        self.value = _struct.unpack(">l", buf[:required_buffer_length])[0]
        return self, buf[required_buffer_length:]

class Float32(AtomicType):
    typeTag = 'f'

    def __init__(self, value=0.0):
        self.value = value

    def toBuffer(self):
        return _struct.pack(">f", self.value)

    @staticmethod
    def fromBuffer(buf):
        self = Float32(0)
        required_buffer_length = _struct.calcsize(">f")
        if len(buf) < required_buffer_length:
            return None, buf
        self.value = _struct.unpack(">f", buf[:required_buffer_length])[0]
        return self, buf[required_buffer_length:]

class String(AtomicType):
    typeTag = 's'

    def __init__(self, value=""):
        self.value = value

    def toBuffer(self):
        buf = self.value.encode("ascii") + b"\0"
        buf += b"\0" * ((len(buf)+3)//4*4 - len(buf))
        return buf

    @staticmethod
    def fromBuffer(buf):
        index = 0
        length = -1
        while index < len(buf) and length == -1:
            if buf[index] == 0:
                length = index
                break
            index += 1

        if length == -1:
            return None, buf

        while (index + 1) % 4 != 0:
            if buf[index] != 0:
                return None, buf
            index += 1

        try:
            decoded = buf[:length].decode("ascii")
        except UnicodeDecodeError:
            return None, buf

        self = String(decoded)

        return self, buf[index+1:]

class Blob(AtomicType):
    typeTag = 'b'

    def __init__(self, value=b""):
        self.value = value

    def toBuffer(self):
        buf = _struct.pack(">l", len(self.value)) + self.value
        buf += b"\0" * ((len(buf)+3)//4*4 - len(buf))
        return buf

    @staticmethod
    def fromBuffer(buf):
        required_buffer_length = _struct.calcsize(">l")
        if len(buf) < required_buffer_length:
            return None, buf
        blob_length = _struct.unpack(">l", buf[:required_buffer_length])[0]
        if len(buf) < required_buffer_length + blob_length:
            return None, buf
        self = Blob(buf[required_buffer_length:required_buffer_length + blob_length])

        padded_blob_length = blob_length
        while padded_blob_length % 4 != 0:
            if required_buffer_length + padded_blob_length >= len(buf):
                return None, buf
            if buf[required_buffer_length + padded_blob_length] != 0:
                return None, buf
            padded_blob_length += 1
        return self, buf[required_buffer_length + padded_blob_length:]


class Boolean(AtomicType):
    def __init__(self, value):
        self.value = value
        if self.value:
            self.typeTag = "T"
        else:
            self.typeTag = "F"

    def toBuffer(self):
        return b""


class BooleanTrue(Boolean):
    typeTag = 'T'
    
    def __new__(cls):
        return Boolean(True)

    @staticmethod
    def fromBuffer(buf):
        return BooleanTrue(), buf

class BooleanFalse(Boolean):
    typeTag = 'F'
    
    def __new__(cls):
        return Boolean(False)

    @staticmethod
    def fromBuffer(buf):
        return BooleanFalse(), buf


allTypes = {Int32, Float32, String, Blob, BooleanTrue, BooleanFalse}
allTypesByTag = {t.typeTag:t for t in allTypes}
