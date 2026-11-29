import sys, os; sys.path.insert(0, '../../alati')
from animacija import *
from glas_tajming import uskladi
FT = '../../materijal/pf/'; GRID = grid_bg(); GL = '../../materijal/pf/glas/2026-12-07_zapisnik-sastanak_'
T = [l.strip() for l in open('glas.txt', encoding='utf-8') if l.strip()]
def s1(t, d):
    im = photo_bg(FT + 'AI_pf_sala_sastanak2.jpg', t, d, 1.0, 1.22, 0.5, 0.6, dark=0.45)
    im = slam(im, t, 0.0, 'Sastanak: ponedjeljak', size=96, y=430)
    im = slam(im, t, 0.6, 'Petak: čiji je zadatak?', size=88, y=680, color=RED)
    im = slam(im, t, 1.2, 'AI to zapiše umjesto vas', size=58, y=850, color=A, font='Inter-SemiBold.otf')
    return handle_bar(cflow(im, t, d, T[0], hl={'niko'}))
def s2(t, d):
    im = GRID.copy()
    im = slam(im, t, 0.0, 'Bez zapisnika', size=100, y=380, color=WH, box=False)
    im = list_items(im, t, 0.3, ['Šta je odlučeno?', 'Ko to radi?', 'Do kada?'], y0=560, gap=170, every=0.4, num=False, colr=[RED, RED, RED])
    return handle_bar(cflow(im, t, d, T[1], y=1400, hl={'vlasnika.'}))
def s3(t, d):
    im = photo_bg(FT + 'AI_pf_sastanak_laptop2.jpg', t, d, 1.5, 1.7, 0.75, 0.62, dark=0.5)
    im = slam(im, t, 0.0, 'Snimak → zapisnik', size=96, y=520, color=A)
    im = steps(im, t, 0.4, ['Snimak sastanka', 'Prepis', 'Zapisnik'], y0=700, every=0.45)
    return handle_bar(cflow(im, t, d, T[2], y=1500, hl={'zapisnik.'}))
def s4(t, d):
    im = GRID.copy()
    im = top_pill(im, t, 0.0, 'Zapisnik', 'primjer', y=150, size=84)
    im = list_items(im, t, 0.3, ['Ponuda za tender · Nabavka · 10.12.', 'Budžet za 2027. · Finansije · 15.12.', 'Novi dobavljač · Logistika · 18.12.'], y0=520, gap=200, every=0.4, num=True)
    return handle_bar(cflow(im, t, d, T[3], y=1400, hl={'rokove.'}))
def s5(t, d):
    im = GRID.copy()
    im = top_pill(im, t, 0.0, 'Podsjetnik', 'prije roka', y=150, size=84)
    im = phone(im, t, x0=170, y0=480, w=740, h=860, time='08:00', notes=[(0.3, A, 'Ponuda za tender', 'Rok sutra · Nabavka'), (1.0, A, 'Budžet za 2027.', 'Rok za 3 dana · Finansije')])
    return handle_bar(cflow(im, t, d, T[4], y=1560, hl={'podsjetnik'}))
def s6(t, d):
    return end_card(t, 'Želite ovo u svojoj firmi?', 'Pišite nam u poruke')
scenes = [(2.2, s1), (2.0, s2), (2.2, s3), (2.4, s4), (2.2, s5), (2.0, s6)]
sfx = [(0.0, 'whoosh'), (0.6, 'alarm'), (2.2, 'pop'), (2.5, 'tick'), (2.9, 'tick'), (3.3, 'tick'), (4.2, 'whoosh'), (4.6, 'tick'), (5.05, 'tick'), (5.5, 'tick'), (6.4, 'pop'), (6.7, 'tick'), (7.1, 'tick'), (7.5, 'tick'), (8.8, 'pop'), (9.1, 'ping'), (9.8, 'ping'), (11.0, 'ping')]
scenes, sfx, voice = uskladi(scenes, sfx, GL, lead=0.1, pad=0.3)
if len(sys.argv) > 1:
    for i, (dur, fn) in enumerate(scenes):
        for j, u in enumerate((0.05, 0.6)): fn(dur * u, dur).save(f'{sys.argv[1]}/k_{i}{j}.jpg', quality=80)
else:
    render(scenes, 'video.mp4', sfx, voice=voice, seed='2026-12-07', xf=4)
