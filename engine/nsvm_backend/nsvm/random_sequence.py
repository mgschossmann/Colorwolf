import ctypes as _ctypes
from .. import nsvm as _nsvm

def generate_random_sequence(seed, length):
    dst_buf = (_ctypes.c_double * length)()
    _nsvm.c_library.generate_random_sequence(seed, dst_buf, length)
    return list(dst_buf)

def generate_random_permutation(seed, length, real_count):
    dst_buf = (_ctypes.c_int64 * length)()
    _nsvm.c_library.generate_random_permutation(seed, dst_buf, length, real_count)
    return list(dst_buf)