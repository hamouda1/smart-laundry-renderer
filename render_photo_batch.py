"""Offline photo-based editorial drafts. No account, network, or publishing access."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
W,H = 1000,1500
FONTROOT=Path("/usr/share/fonts/truetype")
FONTS={
    "serif": FONTROOT/"dejavu/DejaVuSerif.ttf",
    "sans": FONTROOT/"liberation2/LiberationSans-Regular.ttf",
    "bold": FONTROOT/"liberation2/LiberationSans-Bold.ttf"
}
def font(size, family):
    p=FONTS[family]
    if not p.exists():
        p=FONTROOT/"dejavu"/("DejaVuSans-Bold.ttf" if family=="bold" else "DejaVuSans.ttf")
    return ImageFont.truetype(str(p),size)
def lines(draw,text,f,maxw):
    result=[]; line=""
    for word in text.split():
        candidate=(line+" "+word).strip()
        if draw.textlength(candidate,font=f)>maxw and line:
            result.append(line); line=word
        else: line=candidate
    if line: result.append(line)
    return result
def block(draw,text,box,color,family="serif",size=78,minsize=34,center=False):
    x,y,w,h=box
    for sz in range(size,minsize-1,-1):
        f=font(sz,family); ls=lines(draw,text,f,w)
        step=int(sz*1.16)
        if len(ls)*step<=h and all(draw.textlength(l,font=f)<=w for l in ls):
            for i,l in enumerate(ls):
                xx=x+(w-draw.textlength(l,font=f))/2 if center else x
                draw.text((xx,y+i*step),l,font=f,fill=color,anchor="lt")
            return
    raise ValueError("Text cannot fit: "+text)
def photo_tile(canvas,photo,box,outline=None):
    x,y,w,h=box; d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x,y,x+w,y+h),radius=20,fill="#FFFFFF",outline=outline,width=3 if outline else 1)
    pic=ImageOps.contain(photo,(w-26,h-26),Image.Resampling.LANCZOS)
    canvas.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2))
def draw_pin(photo,brand,green,paper,accent,pin,i,brand_header):
    # Ten separately composed editorial layouts. All retain the complete source photo.
    cream="#F9F6EF"; white="#FFFFFF"; ink="#24332F"; dark=green
    design=pin["design"]; head=design["overlay_headline"]; sub=design["supporting_text"]
    category=pin["category"].replace("_"," ").upper()
    layout=i-1
    bg=[cream,paper,dark,cream,paper,dark,cream,paper,dark,cream][layout]
    c=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(c)
    light=bg==dark
    foreground=white if light else ink
    # Every header and footer remain unobstructed, including Pinterest mobile crops.
    d.text((64,52),brand_header,font=font(27,"bold"),fill=foreground,anchor="lt")
    d.text((936,52),f"{i:02d}",font=font(27,"bold"),fill=foreground,anchor="rt")
    d.line((64,99,936,99),fill=accent,width=3)
    d.text((64,1439),brand,font=font(28,"bold"),fill=foreground,anchor="ls")
    d.text((936,1439),"READ THE GUIDE  ›",font=font(27,"bold"),fill=foreground,anchor="rs")
    def label(x,y,color=foreground):
        d.text((x,y),category,font=font(25,"bold"),fill=color,anchor="lt")
    def b(t,x,y,w,h,col=foreground,fam="serif",size=82,center=False):
        block(d,t,(x,y,w,h),col,fam,size,34,center)
    if layout==0:
        label(66,138); b(head,64,186,870,240,size=87)
        photo_tile(c,photo,(64,438,872,740))
        b(sub,66,1215,868,160,fam="sans",size=46)
    elif layout==1:
        photo_tile(c,photo,(64,130,872,735),outline=accent)
        label(66,905); b(head,66,954,868,260,size=82)
        b(sub,66,1230,868,155,fam="sans",size=43)
    elif layout==2:
        label(66,140); b(head,64,196,870,250,size=79)
        photo_tile(c,photo,(95,459,810,730))
        b(sub,95,1225,810,150,fam="sans",size=43,center=True)
    elif layout==3:
        d.rectangle((0,118,1000,840),fill=paper)
        photo_tile(c,photo,(72,145,856,660))
        label(66,875); b(head,66,924,865,260,size=80)
        d.line((66,1195,934,1195),fill=accent,width=4)
        b(sub,66,1230,865,150,fam="sans",size=44)
    elif layout==4:
        label(66,138); b(head,64,189,870,240,size=80,center=True)
        d.rounded_rectangle((42,445,958,1215),radius=34,fill=dark)
        photo_tile(c,photo,(77,477,846,706))
        b(sub,72,1250,856,140,fam="sans",size=42,center=True)
    elif layout==5:
        photo_tile(c,photo,(64,134,872,760))
        label(66,930,accent); b(head,64,982,872,240,size=77)
        b(sub,66,1245,868,145,fam="sans",size=42)
    elif layout==6:
        label(66,135)
        d.rectangle((64,180,936,435),fill=dark)
        b(head,91,207,818,205,white,size=76)
        photo_tile(c,photo,(64,457,872,721),outline=accent)
        b(sub,66,1210,868,163,fam="sans",size=46)
    elif layout==7:
        label(66,136)
        photo_tile(c,photo,(64,180,872,715))
        d.rounded_rectangle((64,925,936,1368),radius=30,fill=cream)
        b(head,94,958,810,235,size=75)
        b(sub,94,1211,810,143,fam="sans",size=41)
    elif layout==8:
        label(66,139,accent)
        b(head,64,185,870,245,size=80)
        photo_tile(c,photo,(64,446,872,717))
        d.rounded_rectangle((64,1193,936,1385),radius=24,fill=cream)
        b(sub,92,1219,816,145,ink,fam="sans",size=43)
    else:
        label(66,136)
        b(head,66,188,868,242,size=81)
        b(sub,66,452,868,150,fam="sans",size=42)
        photo_tile(c,photo,(64,620,872,753),outline=accent)
    return c

def render_batch(brief, photo_path, output):
    brand=brief["brand"].strip()
    header=brief.get("header","SMART LAUNDRY SPACES").strip()
    palette=brief.get("palette",["#21483C","#E8E6DA","#D5AE72"])
    if len(palette)!=3 or not all(re.fullmatch(r"#[0-9a-fA-F]{6}",c) for c in palette):
        raise ValueError("Expected three hexadecimal colors")
    if not brand or not header or len(brand)>40 or len(header)>40:
        raise ValueError("Invalid brand/header length")
    items=brief["items"]
    if len(items)!=10 or len({p["id"] for p in items})!=10:
        raise ValueError("Exactly ten unique Pin IDs required")
    if any(not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",p["id"]) for p in items):
        raise ValueError("Invalid Pin ID")
    if output.exists():
        raise ValueError("Use a new output directory; existing drafts are never overwritten")
    if photo_path.stat().st_size>20_000_000:
        raise ValueError("Source photo too large")
    source=photo_path.read_bytes()
    with Image.open(photo_path) as im:
        if im.width*im.height>40_000_000 or min(im.size)<400:
            raise ValueError("Source image dimensions outside permitted range")
        im.load()
        photo=ImageOps.exif_transpose(im).convert("RGB")
    # Render everything before creating the destination, to avoid partial output on layout failures.
    drafts=[]
    for i,item in enumerate(items,1):
        if not all(isinstance(item.get(k),str) and item[k].strip() for k in ("id","category")):
            raise ValueError("Missing Pin identity/category")
        d=item["design"]
        if not all(isinstance(d.get(k),str) and d[k].strip() for k in ("overlay_headline","supporting_text")):
            raise ValueError("Both editorial text fields are required")
        if len(item["category"])>40:
            raise ValueError("Category too long")
        drafts.append((item,draw_pin(photo,brand,*palette,item,i,header)))
    output.mkdir(parents=True)
    sheet=Image.new("RGB",(1250,750),"#E6E1D8")
    rows=[]
    for i,(item,img) in enumerate(drafts):
        file=output/(item["id"]+".jpg")
        img.save(file,"JPEG",quality=94,optimize=True,subsampling=0)
        with Image.open(file) as im:
            im.load()
            if im.size!=(W,H):
                raise ValueError("Unexpected rendered dimensions")
        thumb=ImageOps.contain(img,(240,360))
        sheet.paste(thumb,(i%5*250+5,i//5*375+5))
        rows.append({"pin_id":item["id"],"path":file.name,"sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"width":W,"height":H,"status":"needs_review"})
    if len({r["sha256"] for r in rows})!=10:
        raise ValueError("Identical output images")
    sheet.save(output/"contact-sheet.jpg","JPEG",quality=90)
    manifest={"status":"needs_review","source_photo_sha256":hashlib.sha256(source).hexdigest(),"items":rows,
              "method":"Full source photo preserved; no product reconstruction; human review required"}
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief",type=Path)
    p.add_argument("photo",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    render_batch(json.loads(a.brief.read_text(encoding="utf-8")),a.photo,a.output)
