import ctypes as _ctypes

class _timespec(_ctypes.Structure):
    _fields_ = [("tv_sec", _ctypes.c_long), ("tv_nsec", _ctypes.c_long)]

class _itimerspec(_ctypes.Structure):
    _fields_ = [("it_interval", _timespec), ("it_value", _timespec)]

def createTimerfd(frequency):
    libc = _ctypes.CDLL(None)

    libc.timerfd_create.argtypes = (_ctypes.c_int, _ctypes.c_int)
    libc.timerfd_create.restype = _ctypes.c_int
    libc.timerfd_settime.argtypes = (_ctypes.c_int, _ctypes.c_int, _ctypes.POINTER(_itimerspec), _ctypes.POINTER(_itimerspec))
    libc.timerfd_settime.restype = _ctypes.c_int
    timerfd = libc.timerfd_create(_ctypes.c_int(1), _ctypes.c_int(0))

    interval = _itimerspec(_timespec(0, round(1000000000/frequency)), _timespec(0, round(1000000000/frequency)))

    libc.timerfd_settime(_ctypes.c_int(timerfd), _ctypes.c_int(0), interval, None)
    return timerfd
