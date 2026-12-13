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

def float8_add(a,b) :
    sign1,exponent1,mantissa1=decode(a)
    sign2,exponent2,mantissa2=decode(b)
    mantissa1=mantissa1<<7
    mantissa2=mantissa2<<7
    
    if(exponent1<exponent2):
        difference=exponent2-exponent1
        mantissa1=mantissa1>>difference
        exponent=exponent2
    elif(exponent2<exponent1):
        difference=exponent1-exponent2
        mantissa2=mantissa2>>difference
        exponent=exponent1
    else:
        exponent=exponent1

    if (sign1==1):
        mantissa1=-mantissa1
    if(sign2==1):
        mantissa2=-mantissa2
    result=mantissa1+mantissa2
    if(result==0):
        return 0
    if(result<0):
        sign=1
        result=-result
    else:
        sign=0
    while(result>2047):
        result=result>>1
        exponent+=1
    while(result<1024):
        result=result<<1
        exponent-=1
    if(exponent>3):
        raise ValueError("FLOAT OVERFLOW")
    elif(exponent<-4):
        return 0
    result=result>>7
    return encode (sign,exponent,result)
def float8_to_value(value):
    sign,exponent,mantissa=decode(value)
    mantissa=mantissa/16 #decode fonksiyonundan gelen mantissa tam sayı oluyor  kesirli sayıya çevirmek için 16ya böleriz 1000->8->8/16->0.5
    result=mantissa*(2**exponent)#exponent;gerçek üsle çarparız 4 çıkarılmış haliyle 
    if(sign==1):
        result=-result
    return result