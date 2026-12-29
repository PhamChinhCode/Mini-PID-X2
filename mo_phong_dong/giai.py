"""Bo giai luoi dien tro 2 lop cho mot net: G.V = I, o vuong canh h."""
import json, os
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
T_CU = 35e-6                       # dong 1 oz sau gia cong
T_VIA = 18e-6                      # lop ma thanh lo toi thieu
RHO = 1.72e-8 * (1 + .00393 * 50)  # dong o 70 do C
R_THIEC = 1.3e-7 * 1e-4            # ohm.m2, lop thiec 0,1 mm
geo = lambda f='hinh_hoc.json': json.load(open(os.path.join(HERE, f)))
def raster(polys, size, h, k=5):   # ve min gap k lan roi lay diem giua moi o
    W, H = int(round(size[0] / h)), int(round(size[1] / h))
    im = Image.new('1', (W * k, H * k)); dr = ImageDraw.Draw(im)
    for q in polys:
        if len(q) > 2: dr.polygon([(x / h * k - .5, y / h * k - .5) for x, y in q], fill=1)
    return np.array(im)[k // 2::k, k // 2::k]
def disk(c, r, shape, h):
    y, x = np.ogrid[:shape[0], :shape[1]]
    return ((x + .5) * h - c[0]) ** 2 + ((y + .5) * h - c[1]) ** 2 <= r * r
class Luoi:
    def __init__(s, g, net, h=.05):
        s.h, s.net = h, net
        s.m = np.stack([raster(g['nets'][net][l], g['size'], h) for l in 'FB'])
        for v in g['vias']:            # lo via rong: bo dong trong lo
            if v['net'] == net and v['kind'] == 'via': s.m &= ~disk(v['xy'], v['d'] / 2, s.m.shape[1:], h)
        s.id = np.full(s.m.shape, -1); s.id[s.m] = np.arange(s.m.sum()); s.n = int(s.m.sum())
        s.r, s.c, s.v = [], [], []; s.gs = T_CU / RHO; s.vias = []; s.nut = {}
        for ax in (1, 2):
            a = s.id[:, :-1, :] if ax == 1 else s.id[:, :, :-1]; b = s.id[:, 1:, :] if ax == 1 else s.id[:, :, 1:]
            k = (a >= 0) & (b >= 0); s._g(a[k], b[k], s.gs)
        for v in g['vias']:
            if v['net'] != net: continue
            hole = disk(v['xy'], v['d'] / 2 + (1.5 * h if v['kind'] == 'via' else 0), s.m.shape[1:], h) & s.m[0] & s.m[1]
            if not hole.any(): continue
            Gv = np.pi * v['d'] * 1e-3 * T_VIA / (RHO * 1.6e-3) if v['kind'] == 'via' else 1e4
            k = hole.sum(); s._g(s.id[0][hole], s.id[1][hole], Gv / k); s.vias.append((v, hole, Gv / k))
        s.pads = [q for q in g['pads'] if q['net'] == net]
        s.size = g['size']
    def _g(s, a, b, g): s.r += [a]; s.c += [b]; s.v += [np.broadcast_to(g, np.shape(a)).astype(float)]
    def chan(s, ten, dsach):       # nut gop cho cac chan (ref, num); moi chan 0,3 mohm + thiec
        n = s.nut[ten] = s.n; s.n += 1; s.tap = getattr(s, 'tap', {})
        for ref, num in dsach:
            q = [q for q in s.pads if q['ref'] == ref and q['num'] == num]; assert q, (ref, num, s.net)
            q = max(q, key=lambda q: len(q['poly']) and abs(np.ptp([p[0] for p in q['poly'][0]]) * np.ptp([p[1] for p in q['poly'][0]])))
            pin = s.n; s.n += 1; s._g(np.array([n]), np.array([pin]), 1 / .3e-3); s.tap[ref + '.' + num] = (n, pin)
            for l in q['layers']:
                li = 'FB'.index(l); k = (disk(q['xy'], q['d'] / 2, s.m.shape[1:], s.h) if q['d'] else raster(q['poly'], s.size, s.h)) & s.m[li]
                ids = s.id[li][k]; s._g(np.full(len(ids), pin), ids, (s.h * 1e-3) ** 2 / R_THIEC)
    def giai(s, nguon, tai):       # nguon: nut 0 V; tai: {nut: A} dong rut ra khoi net tai nut do
        r, c, v = map(np.concatenate, (s.r, s.c, s.v)); n = s.n
        A = sp.coo_matrix((np.r_[-v, -v], (np.r_[r, c], np.r_[c, r])), (n, n)).tocsr(); A = A - sp.diags(np.asarray(A.sum(1)).ravel())
        I = np.zeros(n)
        for k, a in tai.items(): I[s.nut[k]] -= a
        z = s.nut[nguon]
        from scipy.sparse.csgraph import connected_components
        lab = connected_components(A, False)[1]; live = lab == lab[z]
        for k in tai: assert live[s.nut[k]], ('net ho', s.net, k)
        k = live.copy(); k[z] = False; k = np.flatnonzero(k)
        V = np.zeros(n); V[k] = spsolve(A[k][:, k].tocsc(), I[k], permc_spec='MMD_AT_PLUS_A'); s.V = V
        U = np.full(s.m.shape, np.nan); U[s.m] = V[:s.m.sum()]; U[s.m] = np.where(live[:s.m.sum()], U[s.m], np.nan); s.U = U
        jx = np.nan_to_num(-np.diff(U, axis=2)) * s.gs; jy = np.nan_to_num(-np.diff(U, axis=1)) * s.gs   # A moi o
        Jx = np.zeros(U.shape); Jy = np.zeros(U.shape)
        Jx[:, :, 1:] += jx / 2; Jx[:, :, :-1] += jx / 2; Jy[:, 1:, :] += jy / 2; Jy[:, :-1, :] += jy / 2
        s.J = np.hypot(Jx, Jy) / s.h                                                      # A/mm be rong
        P = np.zeros(U.shape)
        for d, ax in ((jx, 2), (jy, 1)):
            q = d * d / s.gs / 2; a = [slice(None)] * 3; b = list(a); a[ax] = slice(1, None); b[ax] = slice(None, -1); P[tuple(a)] += q; P[tuple(b)] += q
        s.P = P                                                                          # W moi o
        s.Ivia = [(v, float(np.nansum((U[0][o] - U[1][o]) * gc))) for v, o, gc in s.vias]
        s.Ichan = {k: abs(V[a] - V[b]) / .3e-3 for k, (a, b) in s.tap.items()}
        return s
if __name__ == '__main__':        # kiem tra: dai dong 20 x 1 mm, va dai qua 1 via
    R0 = RHO * 20 / (1 * T_CU) * 1
    P = lambda r, n, x, l: dict(ref=r, num=n, net='T', xy=[x, 2], d=0, layers=[l], poly=[[[x - .1, 1.5], [x + .1, 1.5], [x + .1, 2.5], [x - .1, 2.5]]])
    q = lambda a, b: [[a, 1.5], [b, 1.5], [b, 2.5], [a, 2.5]]
    g = dict(size=[24, 4], nets={'T': {'F': [q(1, 23)], 'B': []}}, vias=[], pads=[P('A', '1', 1.1, 'F'), P('B', '1', 22.9, 'F')])
    s = Luoi(g, 'T'); s.chan('a', [('A', '1')]); s.chan('b', [('B', '1')]); s.giai('a', {'b': 1.})
    mid = s.U[0][40]; L = 20; R = (mid[40] - mid[440]) / 1
    print('dai 20x1 mm: luoi %.3f mohm, ly thuyet %.3f mohm, J %.3f A/mm (dung 1), sai so P %.2f %%' % (R * 1e3, RHO * L * 1e-3 / (1e-3 * T_CU) * 1e3, s.J[0][40, 240], 100 * (s.P.sum() / (-s.V[s.nut['b']]) - 1)))
    g['nets']['T'] = {'F': [q(1, 12.5)], 'B': [q(11.5, 23)]}; g['vias'] = [dict(net='T', xy=[12, 2], d=.3, kind='via')]; g['pads'][1]['layers'] = ['B']
    s = Luoi(g, 'T'); s.chan('a', [('A', '1')]); s.chan('b', [('B', '1')]); s.giai('a', {'b': 1.}); print('dong qua via %.4f A (dung 1)' % s.Ivia[0][1])
