"""Buoc 2: chay cac net nguon cua MiniPID REV 1.1. Dong tinh cho truong hop nang nhat, sau do nhan ti le."""
import pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from giai import *
IM = 1.94    # A moi dong co, muc cat dong DRV8871 (64/33)
I5 = .6      # A, toi da cua LMR51606
IB = .5      # A buck an vao khi VIN = 7 V (0,6 A x 4,9 V / 7 V / 0,85), truong hop nang nhat
IIN = 2 * IM + IB
DS = lambda r, a, b: [(r, str(i)) for i in range(a, b)]
CASE = [  # ten, net, nut {ten: chan}, nut 0 V, tai rut ra (A)
 ('VIN_RAW', '/VIN_RAW', dict(J1=[('J1', '1')], Q1=DS('Q1', 5, 9)), 'J1', dict(Q1=IIN)),
 ('VIN', 'VIN', dict(Q1=DS('Q1', 1, 4), U4=[('U4', '5')], U5=[('U5', '5')], U1=[('U1', '5')]), 'Q1', dict(U4=IM, U5=IM, U1=IB)),
 ('GND', 'GND', dict(J1=[('J1', '2')], U4=[('U4', '7')], U5=[('U5', '7')], U1=[('U1', '2')], J8=[('J8', '5')], U2=[('U2', '2')], U3=DS('U3', 8, 9) + [('U3', n) for n in ('23', '35', '47')], EN=[('J2', '2'), ('J3', '2')]), 'J1', dict(U4=-IM, U5=-IM, J8=-.3, U3=-.15, EN=-.15, U1=.6 - IB + .15 - .15)),
 ('M1_OUT1', '/M1_OUT1', dict(U=[('U4', '6')], J=[('J2', '1')]), 'U', dict(J=IM)),
 ('M1_OUT2', '/M1_OUT2', dict(U=[('U4', '8')], J=[('J2', '6')]), 'U', dict(J=IM)),
 ('M2_OUT1', '/M2_OUT1', dict(U=[('U5', '6')], J=[('J3', '1')]), 'U', dict(J=IM)),
 ('M2_OUT2', '/M2_OUT2', dict(U=[('U5', '8')], J=[('J3', '6')]), 'U', dict(J=IM)),
 ('BUCK_SW', '/BUCK_SW', dict(U1=[('U1', '6')], L1=[('L1', '1')]), 'U1', dict(L1=I5)),
 ('+5V_BUCK', '/+5V_BUCK', dict(L1=[('L1', '2')], D4=[('D4', '2')]), 'L1', dict(D4=I5)),
 ('+5V', '+5V', dict(D4=[('D4', '1')], U2=[('U2', '1')], J8=[('J8', '1')]), 'D4', dict(U2=.3, J8=.3)),
 ('+3V3', '+3V3', dict(U2=[('U2', '5')], U3=[('U3', n) for n in ('1', '9', '24', '36', '48')], J2=[('J2', '5')], J3=[('J3', '5')]), 'U2', dict(U3=.15, J2=.075, J3=.075)),
 ('VBUS', '/VBUS', dict(J4=[('J4', n) for n in ('A4', 'B4')], D3=[('D3', '2')]), 'J4', dict(D3=.5)),
]
def run(c, h=.05):
    t = time.time(); ten, net, nut, ng, tai = c
    s = Luoi(geo(), net, h)
    for k, ch in nut.items(): s.chan(k, ch)
    s.giai(ng, tai)
    return dict(ten=ten, net=net, h=s.h, U=s.U, J=s.J, P=s.P, m=s.m, Ivia=s.Ivia, Ichan=s.Ichan, V={k: float(s.V[n]) for k, n in s.nut.items()}, tai=tai, t=time.time() - t)
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(run, CASE))
    pickle.dump(R, open(sys.argv[1], 'wb'))
    for r in R:
        J = np.nan_to_num(r['J']); h = r['h']; print('\n== %s  tai %s  (%.0f s)' % (r['ten'], r['tai'], r['t']))
        print('   sut ap mV:', {k: round(v * 1e3, 1) for k, v in r['V'].items()}, ' ton hao dong %.1f mW' % (np.nansum(r['P']) * 1e3))
        for li, l in enumerate('FB'):
            # lam muot 0,3 mm de bo diem ky di o goc nhon
            from scipy.ndimage import uniform_filter
            k = max(1, int(round(.3 / h))); m = r['m'][li].astype(float); A = uniform_filter(J[li], k) / np.maximum(uniform_filter(m, k), .3) * r['m'][li]
            top = []; B = A.copy()
            for _ in range(5):
                y, x = np.unravel_index(B.argmax(), B.shape)
                if B[y, x] < .3: break
                top.append('%.1f A/mm @(%.1f,%.1f)' % (B[y, x], x * h, y * h)); yy, xx = np.ogrid[:B.shape[0], :B.shape[1]]; B[((yy - y) ** 2 + (xx - x) ** 2) * h * h < 2.2 ** 2] = 0
            if top: print('   ', l, top)
        V = sorted(((abs(i), v) for v, i in r['Ivia'] if v['kind'] == 'via'), key=lambda q: -q[0])[:7]
        if V and V[0][0] > .05: print('    via 0,3:', ['%.2f A @(%.1f,%.1f)%s' % (i, *v['xy'], ' ' + v.get('ref', '')) for i, v in V])
        print('    chan:', {k: round(v, 2) for k, v in r['Ichan'].items()})
