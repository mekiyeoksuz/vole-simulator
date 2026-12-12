# float8.py
# float8.py
def decode(byte):
    """Bir baytı (işaret, üs, mantis) olarak ayırır."""
    sign = (byte >> 7) & 0b1
    exp = (byte >> 4) & 0b111
    mant = byte & 0b1111
    return sign, exp, mant


def encode(sign, exp, mant):
    """İşaret, üs ve mantisi tek bir bayta birleştirir."""
    return (sign << 7) | (exp << 4) | mant

def to_float(byte):
    """Yalnızca yazdırma için: baytı Python float'ına çevirir."""
    sign, exp, mant = decode(byte)
    if mant == 0:
        return 0.0
    value = (mant / 16) * (2 ** (exp - 4))
    return -value if sign else value
