# float8.py
def decode(byte):
    """Bir baytı (işaret, üs, mantis) olarak ayırır."""
    sign = (byte >> 7) & 0b1
    exp = (byte >> 4) & 0b111
    mant = byte & 0b1111
    return sign, exp, mant 
