#!/usr/bin/env python3

import ctypes as _ctypes
import os

dll = os.path.join(os.path.dirname(__file__), "DMXtransmitter.so")
_DMXlib = _ctypes.CDLL(dll)

_DMXlib.initInterface.argtypes = ()
_DMXlib.initInterface.restype = _ctypes.c_void_p

_DMXlib.exitInterface.argtypes = (_ctypes.c_void_p,)
_DMXlib.exitInterface.restype = None

_DMXlib.sendData.argtypes = (_ctypes.c_void_p, _ctypes.c_ubyte, _ctypes.c_char_p, _ctypes.c_uint)
_DMXlib.sendData.restype = _ctypes.c_int

class DMXTransmitter:
    def __init__(self):
        self._trC = _DMXlib.initInterface()
        if not self._trC:
            raise(OSError())

    def sendData(self, startCode, channels):
        if self._trC:
            rVal = _DMXlib.sendData(_ctypes.c_void_p(self._trC), startCode, channels, len(channels))
            if rVal != 0:
                raise(OSError())

    def sendChannels(self, channels):
        self.sendData(0, channels)
    
    def __del__(self):
        if self._trC:
            _DMXlib.exitInterface(_ctypes.c_void_p(self._trC))

