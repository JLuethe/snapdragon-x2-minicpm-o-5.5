"""Read a GGUF directory without allocating tensor storage. Accepts a partial file."""
import ctypes as c
import sys
from pathlib import Path

class Params(c.Structure):
    _fields_ = [('no_alloc', c.c_bool), ('ctx', c.c_void_p)]

lib = c.CDLL(str(Path(sys.argv[1]).resolve() / "libggml-base.so"))
lib.gguf_init_from_file.argtypes = [c.c_char_p, Params]
lib.gguf_init_from_file.restype = c.c_void_p
ctx = lib.gguf_init_from_file(bytes(Path(sys.argv[2])), Params(True, None))
if not ctx:
    sys.exit("cannot parse GGUF directory")
lib.gguf_find_key.argtypes = [c.c_void_p, c.c_char_p]
lib.gguf_find_key.restype = c.c_int64
lib.gguf_get_n_tensors.argtypes = [c.c_void_p]
lib.gguf_get_n_tensors.restype = c.c_int64
print("Tensors", lib.gguf_get_n_tensors(ctx))
print("LES layout present", lib.gguf_find_key(ctx, b"les.moe.layout") >= 0)
lib.gguf_free.argtypes = [c.c_void_p]
lib.gguf_free.restype = None
lib.gguf_free(ctx)
