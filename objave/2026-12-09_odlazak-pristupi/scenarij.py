import sys, os; sys.path.insert(0, '../../alati')
from animacija import *
from glas_tajming import uskladi
FT = '../../materijal/pf/'; GRID = grid_bg(); GL = '../../materijal/pf/glas/2026-12-09_odlazak-pristupi_'
T = [l.strip() for l in open('glas.txt', encoding='utf-8') if l.strip()]
PR = ['Mail', 'ERP', 'VPN', 'Dijeljeni folderi']
def s1(t, d):
    im = photo_bg(FT + 'AI_pf_odlazak_sto2.jpg', t, d, 1.0, 1.22, 0.5, 0.6, dark=0.45)
    im = slam(im, t, 0.0, 'VPN: aktivan', size=120, y=470, color=RED)
    im = slam(im, t, 0.6, '30 dana poslije odlaska', size=74, y=640)
    im = slam(im, t, 1.2, '3 koraka, isti dan', size=58, y=800, color=A, font='Inter-SemiBold.otf')
    return handle_bar(cflow(im, t, d, T[0], hl={'vpn'}))
def s2(t, d):
    im = GRID.copy()
    im = slam(im, t, 0.0, 'Još otvoreno', size=100, y=420, color=RED, box=False)
    im = tiles(im, t, 0.3, [(p, False) for p in PR], x0=110, y0=620, w=860)
    im = big_center(im, t, 1.2, 'primjer', size=40, y=930, color=B, font='Inter-Regular.otf')
    return handle_bar(cflow(im, t, d, T[1], y=1400, hl={'otvoreni'}))
def s3(t, d):
    im = photo_bg(FT + 'AI_pf_serverska.jpg', t, d, 1.05, 1.3, 0.5, 0.5, dark=0.5)
    im = slam(im, t, 0.0, '1  Isti dan', size=100, y=440, color=A)
    im = steps(im, t, 0.3, ['Mail ugašen', 'ERP ugašen', 'VPN ugašen'], y0=600, every=0.45)
    return handle_bar(cflow(im, t, d, T[2], y=1500, hl={'istog', 'dana.'}))
def s4(t, d):
    im = GRID.copy()
    im = slam(im, t, 0.0, '2  Zajedničke lozinke', size=84, y=400, color=A)
    im = list_items(im, t, 0.3, ['Wi-Fi mreža', 'Administratorski nalozi', 'Portali dobavljača'], y0=580, gap=170, every=0.4, num=False)
    return handle_bar(cflow(im, t, d, T[3], y=1400, hl={'lozinke'}))
def s5(t, d):
    im = GRID.copy()
    im = top_pill(im, t, 0.0, '3  Lista pristupa', 'za svakog zaposlenog', y=150, size=84)
    im = tiles(im, t, 0.3, [(p, False) for p in PR], x0=110, y0=560, w=860) if t < 1.1 else tiles(im, t, 0.0, [(p + ' ✓', True) for p in PR], x0=110, y0=560, w=860)
    im = big_center(im, t, 1.1, 'Odlazak: sve zatvoreno', size=56, y=900, color=GRN, font='Inter-SemiBold.otf')
    return handle_bar(cflow(im, t, d, T[4], y=1400, hl={'listu', 'pristupa.'}))
def s6(t, d):
    return end_card(t, 'Koliko dana ostaje pristup?', 'Napišite u komentar')
scenes = [(2.2, s1), (2.0, s2), (2.2, s3), (2.0, s4), (2.2, s5), (2.0, s6)]
sfx = [(0.0, 'alarm'), (0.6, 'whoosh'), (2.2, 'pop'), (2.5, 'tick'), (2.65, 'tick'), (2.8, 'tick'), (2.95, 'tick'), (4.2, 'whoosh'), (4.5, 'tick'), (4.95, 'tick'), (5.4, 'tick'), (6.4, 'pop'), (6.7, 'tick'), (7.1, 'tick'), (7.5, 'tick'), (8.4, 'pop'), (9.5, 'ping'), (10.6, 'ping')]
scenes, sfx, voice = uskladi(scenes, sfx, GL, lead=0.1, pad=0.3)
if len(sys.argv) > 1:
    for i, (dur, fn) in enumerate(scenes):
        for j, u in enumerate((0.05, 0.6)): fn(dur * u, dur).save(f'{sys.argv[1]}/k_{i}{j}.jpg', quality=80)
else:
    render(scenes, 'video.mp4', sfx, voice=voice, seed='2026-12-09', xf=4)
