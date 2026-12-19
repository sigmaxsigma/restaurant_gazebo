import xml.etree.ElementTree as ET, os
src = os.path.expanduser('~/Gazebo-Worlds/world/restaurant.world')
dst = os.path.expanduser('~/restaurant_ws/src/restaurant_gazebo/worlds/restaurant_wide.world')
os.makedirs(os.path.dirname(dst), exist_ok=True)
tree = ET.parse(src); root = tree.getroot()
world = root if root.tag == 'world' else root.find('world')
def name_of(el):
    if el.get('name'): return el.get('name')
    n = el.find('name'); return n.text if n is not None else ''
targets = ('table', 'chair')
removed = 0
for el in list(world):
    if el.tag in ('model', 'include') and any(t in name_of(el).lower() for t in targets):
        world.remove(el); removed += 1
state = world.find('state')
if state is not None:
    for el in list(state):
        if el.tag == 'model' and any(t in (el.get('name') or '').lower() for t in targets):
            state.remove(el); removed += 1
def add_model(name, x, y, yaw, boxes):
    m = ET.SubElement(world, 'model'); m.set('name', name)
    ET.SubElement(m, 'static').text = 'true'
    ET.SubElement(m, 'pose').text = f'{x} {y} 0 0 0 {yaw}'
    l = ET.SubElement(m, 'link'); l.set('name', 'l')
    for i, (px, py, pz, sx, sy, sz) in enumerate(boxes):
        v = ET.SubElement(l, 'visual'); v.set('name', f'v{i}')
        ET.SubElement(v, 'pose').text = f'{px} {py} {pz} 0 0 0'
        g = ET.SubElement(v, 'geometry'); b = ET.SubElement(g, 'box')
        ET.SubElement(b, 'size').text = f'{sx} {sy} {sz}'
        c = ET.SubElement(l, 'collision'); c.set('name', f'c{i}')
        ET.SubElement(c, 'pose').text = f'{px} {py} {pz} 0 0 0'
        g2 = ET.SubElement(c, 'geometry'); b2 = ET.SubElement(g2, 'box')
        ET.SubElement(b2, 'size').text = f'{sx} {sy} {sz}'
chair = [(0,0,0.45,0.42,0.42,0.05), (0,-0.19,0.75,0.42,0.05,0.6)]
wide = [(0,2),(0,-2),(5,2),(5,-2)]
for i,(x,y) in enumerate(wide):
    inc = ET.SubElement(world, 'include')
    ET.SubElement(inc, 'uri').text = 'model://table'
    ET.SubElement(inc, 'name').text = f'wide_table{i}'
    ET.SubElement(inc, 'pose').text = f'{x} {y} 0 0 0 0'
    add_model(f'wide_chair{i}a', x, y+0.8, 3.14159, chair)
    add_model(f'wide_chair{i}b', x, y-0.8, 0.0, chair)
tree.write(dst)
print('removed', removed, 'crowded tables/chairs -> wrote', dst)
