"""random() de Remotion, à l'identique : même graine = même valeur que dans les décors Remotion."""


def _i32(x):
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x & 0x80000000 else x


def _imul(a, b):
    return _i32((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF))


def _mulberry32(a):
    t = _i32(a + 0x6D2B79F5)
    t = _imul(t ^ ((t & 0xFFFFFFFF) >> 15), t | 1)
    t ^= _i32(t + _imul(t ^ ((t & 0xFFFFFFFF) >> 7), t | 61))
    return ((t ^ ((t & 0xFFFFFFFF) >> 14)) & 0xFFFFFFFF) / 4294967296


def _hash(s):
    h = 0
    for ch in s:
        h = _i32((h << 5) - h + ord(ch))
    return h


def random(graine):
    if isinstance(graine, str):
        return _mulberry32(_hash(graine))
    return _mulberry32(_i32(int(graine * 10000000000)))
