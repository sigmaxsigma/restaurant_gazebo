#!/usr/bin/env python3
import os
out_dir = os.path.expanduser("~/restaurant_ws/src/restaurant_gazebo/worlds")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "cafe_wide.world")

tables = [(-3,3),(-3,-3),(0,3),(0,-3),(3,3),(3,-3)]

include_tpl = """  <include>
    <name>{name}</name>
    <uri>model://{model}</uri>
    <pose>{x} {y} 0 0 0 {yaw}</pose>
  </include>
"""
chair_tpl = """  <model name="{name}">
    <static>true</static>
    <pose>{x} {y} 0 0 0 {yaw}</pose>
    <link name="l">
      <visual name="v1"><pose>0 0 0.45 0 0 0</pose><geometry><box><size>0.42 0.42 0.05</size></box></geometry><material><ambient>0.3 0.2 0.1 1</ambient></material></visual>
      <collision name="c1"><pose>0 0 0.45 0 0 0</pose><geometry><box><size>0.42 0.42 0.05</size></box></geometry></collision>
      <visual name="v2"><pose>0 -0.19 0.75 0 0 0</pose><geometry><box><size>0.42 0.05 0.6</size></box></geometry><material><ambient>0.3 0.2 0.1 1</ambient></material></visual>
      <collision name="c2"><pose>0 -0.19 0.75 0 0 0</pose><geometry><box><size>0.42 0.05 0.6</size></box></geometry></collision>
    </link>
  </model>
"""
plant_tpl = """  <model name="{name}">
    <static>true</static>
    <pose>{x} {y} 0 0 0 0</pose>
    <link name="l">
      <visual name="v1"><pose>0 0 0.15 0 0 0</pose><geometry><cylinder><radius>0.2</radius><length>0.3</length></cylinder></geometry><material><ambient>0.45 0.3 0.18 1</ambient></material></visual>
      <collision name="c1"><pose>0 0 0.15 0 0 0</pose><geometry><cylinder><radius>0.2</radius><length>0.3</length></cylinder></geometry></collision>
      <visual name="v2"><pose>0 0 0.75 0 0 0</pose><geometry><sphere><radius>0.4</radius></sphere></geometry><material><ambient>0.15 0.45 0.15 1</ambient></material></visual>
      <collision name="c2"><pose>0 0 0.75 0 0 0</pose><geometry><sphere><radius>0.4</radius></sphere></geometry></collision>
    </link>
  </model>
"""

content = []
for i,(x,y) in enumerate(tables):
    content.append(include_tpl.format(name=f"table{i}", model="cafe_table", x=x, y=y, yaw=0))
    content.append(chair_tpl.format(name=f"chair_a{i}", x=x, y=y+0.7, yaw=3.14159))
    content.append(chair_tpl.format(name=f"chair_b{i}", x=x, y=y-0.7, yaw=0))
for i,(px,py) in enumerate([(6,5),(-6,5),(6,-5),(-6,-5)]):
    content.append(plant_tpl.format(name=f"plant{i}", x=px, y=py))
content.append(include_tpl.format(name="bar0", model="table", x=0, y=-5.5, yaw=0))

world = """<?xml version="1.0"?>
<sdf version="1.6">
<world name="cafe_wide">
  <include><uri>model://ground_plane</uri></include>
  <include><uri>model://sun</uri></include>
  <physics type="ode"><max_step_size>0.001</max_step_size><real_time_factor>1</real_time_factor></physics>
  <model name="wall_n"><static>true</static><pose>0 6.5 0.75 0 0 0</pose>
    <link name="l"><visual name="v1"><geometry><box><size>14 0.2 1.5</size></box></geometry><material><ambient>0.9 0.85 0.75 1</ambient></material></visual>
    <collision name="c1"><geometry><box><size>14 0.2 1.5</size></box></geometry></collision></link></model>
  <model name="wall_s"><static>true</static><pose>0 -6.5 0.75 0 0 0</pose>
    <link name="l"><visual name="v1"><geometry><box><size>14 0.2 1.5</size></box></geometry><material><ambient>0.9 0.85 0.75 1</ambient></material></visual>
    <collision name="c1"><geometry><box><size>14 0.2 1.5</size></box></geometry></collision></link></model>
  <model name="wall_e"><static>true</static><pose>7 0 0.75 0 0 0</pose>
    <link name="l"><visual name="v1"><geometry><box><size>0.2 13 1.5</size></box></geometry><material><ambient>0.9 0.85 0.75 1</ambient></material></visual>
    <collision name="c1"><geometry><box><size>0.2 13 1.5</size></box></geometry></collision></link></model>
  <model name="wall_w"><static>true</static><pose>-7 0 0.75 0 0 0</pose>
    <link name="l"><visual name="v1"><geometry><box><size>0.2 13 1.5</size></box></geometry><material><ambient>0.9 0.85 0.75 1</ambient></material></visual>
    <collision name="c1"><geometry><box><size>0.2 13 1.5</size></box></geometry></collision></link></model>
  <model name="floor"><static>true</static><pose>0 0 0.005 0 0 0</pose>
    <link name="l"><visual name="v1"><geometry><box><size>14 13 0.01</size></box></geometry><material><ambient>0.55 0.35 0.2 1</ambient></material></visual>
    <collision name="c1"><geometry><box><size>14 13 0.01</size></box></geometry></collision></link></model>
""" + "".join(content) + """
</world></sdf>
"""
open(out,"w").write(world)
print("Generated:", out)
