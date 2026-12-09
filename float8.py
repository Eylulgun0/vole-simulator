def decode (value):
    sign = value >>7
    exponent=(((value>>4)&7)-4)
    mantissa=(value&15)
    return sign,exponent,mantissa 

print(decode(sayi))