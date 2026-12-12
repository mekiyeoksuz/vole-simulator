# float8.py
class FloatOverflow(Exception):
    """Gerçek üs 3'ü aştığında fırlatılır."""
    pass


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


def add(a, b):
    """İki 8 bitlik kayan noktalı sayıyı toplar."""
    sa, ea, ma = decode(a)
    sb, eb, mb = decode(b)

    # sıfır durumları
    if ma == 0 and mb == 0:
        return 0
    if ma == 0:
        ea = eb
    if mb == 0:
        eb = ea

    # hizala: küçük üslü sayının mantisi sağa kayar
    exp = max(ea, eb)
    ma = ma >> (exp - ea)
    mb = mb >> (exp - eb)

    # topla veya çıkar
    if sa == sb:
        sign = sa
        m = ma + mb
    elif ma >= mb:
        sign = sa
        m = ma - mb
    else:
        sign = sb
        m = mb - ma
    if m == 0:
        return 0

    # normalleştir
    while m >= 16:
        m = m >> 1
        exp = exp + 1
    while m < 8:
        m = m << 1
        exp = exp - 1

    # sınırlar
    if exp > 7:
        raise FloatOverflow()
    if exp < 0:
        return 0

    return encode(sign, exp, m)