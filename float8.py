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
