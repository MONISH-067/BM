"""Render the local hero artwork with Pillow (optional design-time dependency)."""
from math import cos, sin, pi
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFilter

S = 2
size = (590*S, 400*S)
im = Image.new("RGBA", size)
ink = ImageDraw.Draw(im)
rng = random.Random(17)

def project(x, y, z):
    return ((122 + x + .74*z)*S, (77 + .13*x + .95*y - .42*z)*S)

def polygon(points, color):
    ink.polygon([project(*point) for point in points], fill=color)

def face(x, y, w, h, z, color, radius=5):
    points = []
    for cx, cy, start in [(x+w-radius,y+radius,-90),(x+w-radius,y+h-radius,0),
                           (x+radius,y+h-radius,90),(x+radius,y+radius,180)]:
        for i in range(10):
            angle = (start+i*10)*pi/180
            points.append((cx+radius*cos(angle), cy+radius*sin(angle), z))
    polygon(points, color)

def box(x,y,z,w,h,d,front,side,top):
    polygon([(x,y,z),(x+w,y,z),(x+w,y,z+d),(x,y,z+d)],top)
    polygon([(x+w,y,z),(x+w,y+h,z),(x+w,y+h,z+d),(x+w,y,z+d)],side)
    polygon([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],front)

shadow = Image.new("RGBA",size)
sd = ImageDraw.Draw(shadow)
sd.ellipse((60*S,265*S,469*S,332*S),fill=(28,45,9,70))
im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(13*S)))
# Desktop unit, tilt stand and deep molded CRT shell.
box(-4,183,-4,257,40,147,"#545b49","#333a2e","#828b73")
face(4,186,239,32,-5,"#3d4438",3)
face(22,191,113,5,-6,"#222820",1)
face(146,194,65,3,-6,"#171e18",1)
face(226,196,8,4,-6,"#ceef80",1)
for i in range(17):
    x=8+i*6
    polygon([(x,206,-6),(x+2,206,-6),(x+2,212,-6),(x,212,-6)],"#252d23")
box(55,164,26,141,19,71,"#525a47","#292f26","#949d82")
box(9,3,8,231,159,112,"#434a3b","#434a3d","#939c83")
box(1,0,-2,243,166,28,"#68705c","#535b4a","#a3ab94")
face(0,0,244,166,-3,"#353e31",8)
face(2,1,240,162,-4,"#747d67",8)
face(4,3,236,158,-5,"#626b58",7)
face(14,12,212,132,-6,"#9ba48a",13)
face(16,13,208,129,-7,"#3d4636",12)
face(20,16,201,122,-8,"#19231c",12)
face(24,19,193,116,-9,"#26382b",10)
for i in range(35):
    y=24+i*3.05
    polygon([(29,y,-10),(211,y,-10),(211,y+.55,-10),(29,y+.55,-10)],"#344635")
# Phosphor code prompt.
for coords in [[(87,59),(65,75),(87,90)],[(126,48),(104,102)],[(144,59),(167,75),(144,91)]]:
    ink.line([project(x,y,-11) for x,y in coords],fill="#c9f291",width=6*S,joint="curve")
for i in range(4):
    face(152+i*10,149,6,3,-7,"#30392c",1)
face(208,148,6,3,-7,"#c7f47f",1)
for i in range(11):
    z=39+i*6
    polygon([(240,32,z),(240,32,z+2),(240,81,z+2),(240,81,z)],"#242f25")
# Keyboard with separate staggered keycaps.
box(15,214,-111,239,8,68,"#626d56","#394332","#909a80")
for row in range(4):
    for col in range(14):
        x=20+col*16.4+(row%2)*2
        z=-102+row*14.2
        if row==0 and 3<=col<=7:
            if col!=3: continue
            w=79
        else: w=13
        top=rng.choice(["#a3ad94","#b0b9a2","#98a28a"])
        box(x,210,z,w,4,10,"#66715c","#536149",top)
im.resize((885,600),Image.Resampling.LANCZOS).save(Path(__file__).parent/"static"/"workstation.webp", quality=94, method=6)
