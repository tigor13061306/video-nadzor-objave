import sys, os; sys.path.insert(0, '../../alati')
from animacija import *
from glas_tajming import uskladi
FT = '../../materijal/pf/'; GRID = grid_bg(); GL = '../../materijal/pf/glas/2026-12-11_izvod-uparivanje_'
T = [l.strip() for l in open('glas.txt', encoding='utf-8') if l.strip()]
def s1(t, d):
    im = photo_bg(FT + 'AI_pf_finansije.jpg', t, d, 1.0, 1.22, 0.5, 0.7, dark=0.45)
    im = slam(im, t, 0.0, 'Zaključak mjeseca: dan 3', size=88, y=430)
    im = slam(im, t, 0.6, 'Izvod: još ručno', size=100, y=680, color=RED)
    im = slam(im, t, 1.2, 'Sistem to radi sam', size=58, y=850, color=A, font='Inter-SemiBold.otf')
    return handle_bar(cflow(im, t, d, T[0], hl={'ručno.'}))
def s2(t, d):
    im = GRID.copy()
    im = slam(im, t, 0.0, 'Izvod iz banke', size=96, y=380, color=WH, box=False)
    im = big_center(im, t, 0.2, 'primjer', size=40, y=480, color=B, font='Inter-Regular.otf')
    im = list_items(im, t, 0.3, ['4.280,00 KM · poziv na broj: prazno', '1.175,50 KM · poziv na broj: pogrešan', '12.940,00 KM · dvije fakture'], y0=580, gap=190, every=0.4, num=False, colr=[RED, RED, RED])
    return handle_bar(cflow(im, t, d, T[1], y=1400, hl={'pogrešan', 'prazan.'}))
def s3(t, d):
    im = photo_bg(FT + 'AI_pf_fakture_stol.jpg', t, d, 1.1, 1.35, 0.6, 0.6, dark=0.5)
    im = slam(im, t, 0.0, 'Izvod → faktura', size=100, y=520, color=A)
    im = slam(im, t, 0.6, 'za svaku uplatu', size=64, y=690, font='Inter-SemiBold.otf')
    return handle_bar(cflow(im, t, d, T[2], hl={'fakturu.'}))
def s4(t, d):
    im = GRID.copy()
    im = slam(im, t, 0.0, 'Uparivanje', size=100, y=400, color=A)
    im = steps(im, t, 0.3, ['Iznos', 'Kupac', 'Poziv na broj'], y0=580, every=0.45)
    return handle_bar(cflow(im, t, d, T[3], y=1440, hl={'iznosu,', 'kupcu'}))
def s5(t, d):
    im = GRID.copy()
    im = top_pill(im, t, 0.0, 'Vaš tim', 'samo izuzeci', y=150, size=84)
    im = tiles(im, t, 0.3, [('Faktura 1184', True), ('Faktura 1201', True), ('Faktura 1215', True), ('Faktura 1222', True), ('Faktura 1230', True), ('Za provjeru', False)], x0=110, y0=560, w=860)
    im = big_center(im, t, 0.3, 'primjer', size=40, y=980, color=B, font='Inter-Regular.otf')
    return handle_bar(cflow(im, t, d, T[4], y=1400, hl={'ne', 'prepozna.'}))
def s6(t, d):
    return end_card(t, 'Želite ovo u svojoj firmi?', 'Pišite nam u poruke')
scenes = [(2.2, s1), (2.0, s2), (2.2, s3), (2.0, s4), (2.2, s5), (2.0, s6)]
sfx = [(0.0, 'whoosh'), (0.6, 'alarm'), (2.2, 'pop'), (2.5, 'tick'), (2.9, 'tick'), (3.3, 'tick'), (4.2, 'whoosh'), (4.8, 'pop'), (6.4, 'pop'), (6.7, 'tick'), (7.15, 'tick'), (7.6, 'tick'), (8.4, 'pop'), (8.7, 'ping'), (9.4, 'ping'), (10.6, 'ping')]
scenes, sfx, voice = uskladi(scenes, sfx, GL, lead=0.1, pad=0.3)
if len(sys.argv) > 1:
    for i, (dur, fn) in enumerate(scenes):
        for j, u in enumerate((0.05, 0.6)): fn(dur * u, dur).save(f'{sys.argv[1]}/k_{i}{j}.jpg', quality=80)
else:
    render(scenes, 'video.mp4', sfx, voice=voice, seed='2026-12-11', xf=4)
