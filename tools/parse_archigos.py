# -*- coding: utf-8 -*-
import struct, json
raw=open("research/mada/Archigos_4.1.dta","rb").read()
def find(tag,start=0): 
    i=raw.find(tag.encode(),start); return i
bo=raw[raw.find(b"<byteorder>")+11: raw.find(b"</byteorder>")]  # LSF/MSF
end=['<'] if bo.startswith(b"LS") else ['>']
EK=end[0]  # struct endian
# release
rel=int(raw[raw.find(b"<release>")+9:raw.find(b"</release>")])
# K from variable_types section span; N from header scalar
a=raw.find(b"<variable_types>")+len("<variable_types>"); b=raw.find(b"</variable_types>")
K=(b-a)//2
inn=raw.find(b"<N>")+3; N=struct.unpack(EK+'i',raw[inn:inn+4])[0]
print("release",rel,"byteorder",bo,"K",K,"N",N)
types=[struct.unpack(EK+'H',raw[a+2*i:a+2*i+2])[0] for i in range(K)]
# varnames (each 129-byte slot in dta 117/118)
vn=raw.find(b"<varnames>")+len("<varnames>")
STRIDE=129
names=[]
for i in range(K):
    seg=raw[vn+i*STRIDE: vn+i*STRIDE+STRIDE]; names.append(seg.split(b"\x00")[0].decode('latin-1'))
print("names:",names)
# widths
def width(t):
    if 1<=t<=2045: return t
    if t==32768: return 8
    return {65530:1,65529:2,65528:4,65527:4,65526:8}[t]
ws=[width(t) for t in types]
rowlen=sum(ws)
dat=raw.find(b"<data>")+len("<data>")
print("data off",dat,"rowlen",rowlen,"expected data bytes",N*rowlen,"avail",len(raw)-dat)
print("types:",list(zip(names,types,ws)))
# decode helper
def decode_col(dat,ws,types,idx,N):
    off=dat+sum(ws[:idx]); w=ws[idx]; t=types[idx]; out=[]
    for r in range(N):
        p=off+r*sum(ws)
        if 1<=t<=2045: out.append(raw[p:p+w].split(b"\x00")[0].decode('latin-1'))
        elif t==32768: out.append(raw[p:p+8].hex())
        else:
            fmt={65530:'b',65529:'h',65528:'i',65527:'f',65526:'d'}[t]
            out.append(struct.unpack(EK+fmt,raw[p:p+w])[0])
    return out
# sample key fields
idx={nm:i for i,nm in enumerate(names)}
for col in ["obsid","ccode","startdate","enddate","entry","exit"]:
    if col in idx:
        v=decode_col(dat,ws,types,idx[col],N)
        print("COL",col,"sample:",v[:6],"... last:",v[-3:])
