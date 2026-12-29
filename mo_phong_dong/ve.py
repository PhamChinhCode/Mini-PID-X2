"""Buoc 3: ve ban do mat do dong hai mat (nhin tu tren xuong). python ve.py kq.pkl"""
import pickle, sys
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import uniform_filter
from giai import *
R = pickle.load(open(sys.argv[1], 'rb')); g = geo(); W, H = g['size']
cm = LinearSegmentedColormap.from_list('b', ['#cde2fb', '#86b6ef', '#3987e5', '#1c5cab', '#0d366b'])
plt.rcParams.update({'font.family': 'Segoe UI', 'text.color': '#0b0b0b'})
fig, ax = plt.subplots(2, 1, figsize=(11, 18), facecolor='#fcfcfb', layout='constrained'); h = .05
MARK = {'F': [(3, 35.1, 30.5), (3, 20.2, 30.5), (2, 5.2, 24.6)], 'B': [(1, 44.0, 31.9), (1, 28.6, 31.7), (2, 5.2, 24.6), (4, 22.0, 34.0)]}
CHU = '''1  Dây OUT2 ra động cơ, rộng 0,8 mm: đậm nhất, 3,2 A/mm
2  VIN đổi mặt: chân tụ C1 gánh 1,4 A, 8 via gánh 2,5 A
3  VIN vào chân U4, U5: 2,7 A/mm trên đoạn 0,8 mm dài khoảng 2 mm
4  GND lách giữa chân J3: 2,5 A/mm'''
for a, l, li in ((ax[0], 'F', 0), (ax[1], 'B', 1)):
    cu = np.zeros((int(H / h + .5), int(W / h + .5)), bool)
    for n in g['nets']: cu |= raster(g['nets'][n][l], g['size'], h, 1)
    a.imshow(np.where(cu, .93, 1.), cmap='gray', vmin=0, vmax=1, extent=(0, W, H, 0))
    J = np.zeros(cu.shape)
    for r in R:
        k = max(1, int(round(.3 / r['h']))); m = r['m'][li]
        A = uniform_filter(np.nan_to_num(r['J'][li]), k) / np.maximum(uniform_filter(m.astype(float), k), .3) * m
        if r['h'] != h: A = A.repeat(2, 0).repeat(2, 1)
        J = np.maximum(J, A[:J.shape[0], :J.shape[1]])
    im = a.imshow(np.ma.masked_less(J, .12), cmap=cm, vmin=0, vmax=3.2, extent=(0, W, H, 0), interpolation='nearest')
    for q in g['pads']:
        if q['ref'] in ('J1', 'J2', 'J3', 'J4', 'J8', 'U1', 'U2', 'U3', 'U4', 'U5', 'Q1', 'L1', 'D4') and q['num'] in ('1', 'A1') and (l == 'F'):
            c = np.mean([p['xy'] for p in g['pads'] if p['ref'] == q['ref']], 0)
            a.text(*c, q['ref'], ha='center', va='center', fontsize=10, color='#52514e', bbox=dict(fc='#fcfcfb', ec='none', pad=1, alpha=.8))
    for n, x, y in MARK[l]:
        a.add_patch(plt.Circle((x, y), 2.4 if n == 2 else 1.5, fill=False, ec='#d03b3b', lw=1.8)); a.text(x + (2.1 if n == 2 else 1.3), y - (2.1 if n == 2 else 1.5), str(n), color='#fcfcfb', fontsize=11, weight='bold', ha='center', va='center', bbox=dict(boxstyle='circle,pad=.18', fc='#d03b3b', ec='none'))
    a.set_title({'F': 'Mặt trên', 'B': 'Mặt dưới (nhìn xuyên từ trên xuống)'}[l], loc='left', fontsize=13); a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values(): s.set_color('#c3c2b7')
fig.suptitle('Mật độ dòng trên đồng MiniPID REV 1.1, hai động cơ cùng 1,94 A', x=.01, ha='left', fontsize=15, weight='bold')
cb = fig.colorbar(im, ax=ax, orientation='horizontal', fraction=.022, pad=.01); cb.set_label('A trên mỗi mm bề rộng dây (đồng 1 oz)'); cb.outline.set_visible(False)
fig.supxlabel(CHU, x=.01, ha='left', fontsize=12, linespacing=1.5)
fig.savefig(sys.argv[2], dpi=100, bbox_inches='tight', facecolor='#fcfcfb')
