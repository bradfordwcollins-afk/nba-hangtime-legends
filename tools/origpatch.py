#!/usr/bin/env python3
"""Patch pixels (e.g. Shawn Bradley BRA_NEJ red trim -> blue) of images that live in the ORIGINAL gfx ROMs (u110..u133). Writes patched chips to b3/IMG/rom_orig/."""
import zipfile, json, os, sys
BASE=sys.argv[1] if len(sys.argv)>1 else "nbamhtg_base.zip"   # zip holding the stock u122-u125 image ROMs
OUT="IMG/rom_orig"; os.makedirs(OUT, exist_ok=True)   # patched chips; pack them as mhtg_u_12x_image_rom.u12x
GROUPS={0x800000:(125,124,123,122)}   # byte-plane order per WUNIT_GFX(0x08,i)
z=zipfile.ZipFile(BASE)
chips={}
def chip(n):
    if n not in chips: chips[n]=bytearray(z.read(f"l1.0_nba_hangtime_u_{n}_image_rom.u{n}"))
    return chips[n]
def setbits(bit, val, n=8):
    for i in range(n):
        b=bit+i; A=b>>3; base=max(g for g in GROUPS if g<=A); o=A-base; c=chip(GROUPS[base][o%4]); k=o//4
        if (val>>i)&1: c[k]|=1<<(b&7)
        else: c[k]&=~(1<<(b&7))&0xff
P=json.load(open(PATCH))
for img in P:
    W=img["w"]; ba=img["addr"]; pre_s,post_s=img.get("pre",0),img.get("post",0)
    def get(b,n):
        v=0
        for i in range(n):
            bb=b+i; A=bb>>3; base=max(g for g in GROUPS if g<=A); o=A-base; v|=((chip(GROUPS[base][o%4])[o//4]>>(bb&7))&1)<<i
        return v
    b=ba; pos={}
    for y in range(img["h"]):
        v=get(b,8); b+=8; pre=(v&15)<<pre_s; post=(v>>4&15)<<post_s
        for x in range(W-pre-post): pos[(y,pre+x)]=b; b+=8
    for y,x,val in img["px"]: setbits(pos[(y,x)],val)
for n,c in chips.items():
    open(f"{OUT}/l1.0_nba_hangtime_u_{n}_image_rom.u{n}","wb").write(c)
print("patched",list(chips))
