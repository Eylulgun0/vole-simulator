def decode (value):
    sign = value >>7
    exponent=(((value>>4)&7)-4)
    mantissa=(value&15)
    return sign,exponent,mantissa 


def encode (sign,exponent,mantissa):
    exponent=exponent+4
    sign=sign<<7
    exponent=exponent<<4
    return sign | exponent | mantissa

