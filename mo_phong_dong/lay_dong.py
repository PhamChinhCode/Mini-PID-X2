"""Buoc 1 (chay bang python cua KiCad): xuat hinh hoc dong cua PCB ra hinh_hoc.json (mm, goc tren trai bo)."""
import json, os, sys
import pcbnew as p
here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'MiniPID_Manual.kicad_pcb')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'hinh_hoc.json')
b = p.LoadBoard(os.path.abspath(src)); mm = p.ToMM
bb = b.GetBoardEdgesBoundingBox(); x0, y0 = bb.GetX(), bb.GetY()
XY = lambda q: [round(mm(q.x - x0), 4), round(mm(q.y - y0), 4)]
nets, vias, pads = {}, [], []
def add(net, layer, s):
    L = nets.setdefault(net, {'F': [], 'B': []})['F' if layer == p.F_Cu else 'B']
    s.Fracture() if s.HasHoles() else None
    for k in range(s.OutlineCount()):
        o = s.Outline(k); L.append([XY(o.CPoint(i)) for i in range(o.PointCount())])
def shape(o, layer):
    s = p.SHAPE_POLY_SET(); o.TransformShapeToPolygon(s, layer, 0, p.FromMM(.005), p.ERROR_INSIDE); return s
for z in b.Zones():
    for l in (p.F_Cu, p.B_Cu):
        if z.IsOnLayer(l): add(z.GetNetname(), l, p.SHAPE_POLY_SET(z.GetFilledPolysList(l)))
for t in b.GetTracks():
    for l in (p.F_Cu, p.B_Cu):
        if t.IsOnLayer(l): add(t.GetNetname(), l, shape(t, l))
    if t.GetClass() == 'PCB_VIA': vias.append(dict(net=t.GetNetname(), xy=XY(t.GetPosition()), d=mm(t.GetDrillValue()), kind='via'))
for f in b.GetFootprints():
    for q in f.Pads():
        layers = [l for l in (p.F_Cu, p.B_Cu) if q.IsOnLayer(l)]
        for l in layers: add(q.GetNetname(), l, shape(q, l))
        if not layers: continue
        polys = []
        s = shape(q, layers[0])
        for k in range(s.OutlineCount()):
            o = s.Outline(k); polys.append([XY(o.CPoint(i)) for i in range(o.PointCount())])
        d = mm(q.GetDrillSizeX())
        pads.append(dict(ref=f.GetReference(), num=q.GetNumber(), net=q.GetNetname(), xy=XY(q.GetPosition()), d=d, layers=['F' if l == p.F_Cu else 'B' for l in layers], poly=polys))
        if d and q.GetNetname(): vias.append(dict(net=q.GetNetname(), xy=XY(q.GetPosition()), d=d, kind='via' if d <= .4 else 'chan', ref=f.GetReference()))
json.dump(dict(size=[mm(bb.GetWidth()), mm(bb.GetHeight())], nets=nets, vias=vias, pads=pads), open(out, 'w'))
print(out, len(nets), 'net', len(vias), 'via/chan', len(pads), 'pad')
