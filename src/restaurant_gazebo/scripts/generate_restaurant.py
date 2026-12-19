#!/usr/bin/env python3
import os
WOOD="0.45 0.30 0.18 1"; DARK="0.15 0.12 0.10 1"; RED="0.55 0.12 0.12 1"
GREEN="0.15 0.45 0.15 1"; STEEL="0.6 0.6 0.62 1"; GLASS="0.6 0.8 0.9 1"
FLOOR="0.55 0.40 0.28 1"; TILE="0.70 0.70 0.72 1"; WALL="0.85 0.8 0.7 1"
_id=0
def _n():
    global _id; _id+=1; return _id
def part(kind,pose,params,color):
    i=_n()
    if kind=="box": g=f"<box><size>{params}</size></box>"
    elif kind=="cyl":
        r,l=params; g=f"<cylinder><radius>{r}</radius><length>{l}</length></cylinder>"
    else: g=f"<sphere><radius>{params}</radius></sphere>"
    return (f'<visual name="v{i}"><pose>{pose}</pose><geometry>{g}</geometry>'
            f'<material><ambient>{color}</ambient><diffuse>{color}</diffuse></material></visual>'
            f'<collision name="c{i}"><pose>{pose}</pose><geometry>{g}</geometry></collision>')
def model(name,x,y,yaw,parts):
    return (f'<model name="{name}"><static>true</static><pose>{x} {y} 0 0 0 {yaw}</pose>'
            f'<link name="l">{"".join(parts)}</link></model>')
def table(x,y,i):
    return model(f"table{i}",x,y,0,[
        part("cyl","0 0 0.74 0 0 0",(0.5,0.04),WOOD),
        part("cyl","0 0 0.37 0 0 0",(0.06,0.74),DARK),
        part("cyl","0 0 0.02 0 0 0",(0.3,0.04),DARK)])
def chair(x,y,yaw,i):
    return model(f"chair{i}",x,y,yaw,[
        part("box","0 0 0.45 0 0 0","0.42 0.42 0.05",DARK),
        part("box","0 -0.19 0.75 0 0 0","0.42 0.05 0.60",DARK),
        part("box","0.18 0 0.22 0 0 0","0.05 0.40 0.44",DARK),
        part("box","-0.18 0 0.22 0 0 0","0.05 0.40 0.44",DARK)])
def booth(x,y,i):
    return model(f"booth{i}",x,y,0,[
        part("box","0 0 0.25 0 0 0","1.6 0.6 0.5",RED),
        part("box","0 0.28 0.70 0 0 0","1.6 0.12 0.9",RED)])
def plant(x,y,i):
    return model(f"plant{i}",x,y,0,[
        part("cyl","0 0 0.15 0 0 0",(0.2,0.3),WOOD),
        part("sphere","0 0 0.75 0 0 0",0.4,GREEN)])
def stool(x,y,i):
    return model(f"stool{i}",x,y,0,[
        part("cyl","0 0 0.65 0 0 0",(0.18,0.05),RED),
        part("cyl","0 0 0.32 0 0 0",(0.04,0.64),STEEL)])
M=[]; L=[]
# أرضيتين
M.append(model("floor_dining",3,0,0,[part("box","0 0 0.01 0 0 0","10 10 0.02",FLOOR)]))
M.append(model("floor_kitchen",-4,0,0,[part("box","0 0 0.01 0 0 0","4 10 0.02",TILE)]))
# جدران
M.append(model("wall_n",1,5,0,[part("box","0 0 0.6 0 0 0","14 0.2 1.2",WALL)]))
M.append(model("wall_s",1,-5,0,[part("box","0 0 0.6 0 0 0","14 0.2 1.2",WALL)]))
M.append(model("wall_w",-6,0,0,[part("box","0 0 0.6 0 0 0","0.2 10 1.2",WALL)]))
M.append(model("wall_e",8,0,0,[part("box","0 0 0.6 0 0 0","0.2 10 1.2",WALL)]))
for k,yy in enumerate([-3,0,3]):
    M.append(model(f"window{k}",7.9,yy,0,[part("box","0 0 1.0 0 0 0","0.05 1.5 0.8",GLASS)]))
# حائط المطبخ بفتحة واسعة 1.5م
M.append(model("kit_wall_a",-2,2.875,0,[part("box","0 0 0.6 0 0 0","0.2 4.25 1.2",WALL)]))
M.append(model("kit_wall_b",-2,-2.875,0,[part("box","0 0 0.6 0 0 0","0.2 4.25 1.2",WALL)]))
M.append(model("pass_counter",-2,0,0,[part("box","0 0 0.9 0 0 0","0.5 1.5 0.06",STEEL)]))
M.append(model("kitchen_counter",-5.5,0,0,[part("box","0 0 0.475 0 0 0","0.7 6 0.95",STEEL)]))
# طاولات في صفين، الممر الرئيسي y=0 فاضي بعرض 2م
i=0
for ty in [2.5,-2.5]:
    for tx in [1,4,7]:
        M.append(table(tx,ty,i)); i+=1
        M.append(chair(tx,ty+0.7,3.14159,i)); i+=1
        M.append(chair(tx,ty-0.7,0,i)); i+=1
# كبائن على الحيطة الشمالية (بره الممر)
for k,xx in enumerate([1,4,7]): M.append(booth(xx,4.4,k))
# بار على الحيطة الجنوبية
M.append(model("bar",4,-4.4,0,[
    part("box","0 0 0.5 0 0 0","3 0.7 1.0",WOOD),
    part("box","0 0 1.03 0 0 0","3.2 0.9 0.06",DARK)]))
for k,xx in enumerate([3,4,5]): M.append(stool(xx,-3.6,k))
# نباتات + استاند
M.append(plant(7.5,4.4,0)); M.append(plant(-1.5,4.4,1)); M.append(plant(7.5,-4.4,2))
M.append(model("host_stand",7,-4.4,0,[part("box","0 0 0.5 0 0 0","0.6 0.5 1.0",WOOD)]))
# إضاءة
for k,(lx,ly) in enumerate([(1,2.5),(4,2.5),(7,2.5),(1,-2.5),(4,-2.5),(7,-2.5),(4,-4)]):
    M.append(model(f"lamp{k}",lx,ly,0,[
        part("cyl","0 0 2.2 0 0 0",(0.01,0.5),DARK),
        part("cyl","0 0 1.95 0 0 0",(0.2,0.15),DARK)]))
    L.append(f'<light type="point" name="light{k}"><pose>{lx} {ly} 1.9 0 0 0</pose>'
             f'<diffuse>1 0.95 0.85 1</diffuse><attenuation><range>6</range></attenuation></light>')
world=('<?xml version="1.0"?>\n<sdf version="1.6"><world name="restaurant">'
       '<include><uri>model://ground_plane</uri></include>'
       '<include><uri>model://sun</uri></include>'
       '<physics type="ode"><max_step_size>0.001</max_step_size><real_time_factor>1</real_time_factor></physics>'
       + "".join(M) + "".join(L) + '</world></sdf>')
out=os.path.join(os.path.dirname(__file__),"..","worlds","restaurant.world")
os.makedirs(os.path.dirname(out),exist_ok=True)
open(out,"w").write(world)
print("Generated wide-aisle restaurant:",os.path.abspath(out))
