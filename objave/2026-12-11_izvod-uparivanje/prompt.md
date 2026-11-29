# PROMPT: Reel 2026-12-11_izvod-uparivanje (@pametnija.firma)

Stub: automatizacija poslova · cta: poruke · cilj 20-24 s (najviše 28 s).
Na ekranu SAMO doslovni tekst iz ovog prompta. Bez dodatnog teksta, logotipa i lica.

## Zajedničko (kao objave/2026-11-25_ai-zadatak/prompt.md)
- 1080x1920, 30 fps, prelaz 4 frejma; boje #0E1A2B / #22C3E6 / crvena #EB5757 / zelena / bijela; font Inter; oznaka @pametnija.firma gore lijevo (scene 1-5).
- Glas: gemini-3.8-flash-tts, glas algieba, stil A iz pravila/mediji.md; po sceni jedna rečenica iz glas.txt -> materijal/pf/glas/2026-12-11_izvod-uparivanje_N.wav; obrada kao u alati/priprema.py.
- Trajanje scene = max(plan, glas + 0.4 s) (uskladi lead=0.1, pad=0.3). Titl: cflow (2-4 riječi). Slam ulazi u 0.0 s (135 % -> 100 % za 0.18 s).
- Fotke: samo postojeće (AI_pf_finansije.jpg, AI_pf_fakture_stol.jpg), bez novih.
- Cover: kadar iz 1. sekunde. Muzika: alati/muzika.py (seed = datum).
- Kuka: konkretan trenutak (zaključak mjeseca, treći dan) + šta je pošlo po zlu (izvod ručno) + posljedica (dani rada); obećanje u prve 3 s („Sistem to radi sam“), ispunjeno u scenama 3-5.

## Scene

### Scena 1: Kuka (plan 2.2 s)
- Slika: AI_pf_finansije.jpg, zum 100->122 %, tamno 45 %
- Tekst: „Zaključak mjeseca: dan 3“ bijelo 88 px y430 (dva reda) (0.0 s); „Izvod: još ručno“ crveno 100 px y680 (0.6 s); „Sistem to radi sam“ tirkizno 58 px y850 (1.2 s)
- Glas: „Zaključak mjeseca, treći dan. Izvod se još uparuje ručno.“
- Zvuk: whoosh 0.0, alarm 0.6

### Scena 2: Problem (plan 2.0 s)
- Slika: mreža
- Tekst: „Izvod iz banke“ bijelo 96 px y380; „primjer“ sivo 40 px y480; crvene kartice „4.280,00 KM · poziv na broj: prazno“, „1.175,50 KM · poziv na broj: pogrešan“, „12.940,00 KM · dvije fakture“ (od 0.3 s, svakih 0.4 s)
- Glas: „Stotine uplata, a poziv na broj je pogrešan ili prazan.“
- Zvuk: pop, 3x tick

### Scena 3: Rješenje (plan 2.2 s)
- Slika: AI_pf_fakture_stol.jpg, zum 110->135 %, tamno 50 %
- Tekst: „Izvod → faktura“ tirkizno 100 px y520 (0.0 s); „za svaku uplatu“ bijelo 64 px y690 (0.6 s)
- Glas: „Sistem učita izvod i za svaku uplatu traži fakturu.“
- Zvuk: whoosh, pop 0.6

### Scena 4: Uparivanje (plan 2.0 s)
- Slika: mreža
- Tekst: „Uparivanje“ tirkizno 100 px y400; koraci „Iznos“, „Kupac“, „Poziv na broj“ (od 0.3 s, svakih 0.45 s, zelena kvačica)
- Glas: „Upari je po iznosu, kupcu i pozivu na broj.“
- Zvuk: pop, 3x tick

### Scena 5: Rezultat (plan 2.2 s)
- Slika: mreža
- Tekst: gore „Vaš tim“ / „samo izuzeci“; zelene pločice „Faktura 1184“, „Faktura 1201“, „Faktura 1215“, „Faktura 1222“, „Faktura 1230“ i crvena „Za provjeru“ (od 0.3 s, svakih 0.15 s); „primjer“ sivo 40 px y980
- Glas: „Vaš tim provjerava samo ono što sistem ne prepozna.“
- Zvuk: pop, ping, ping

### Scena 6: Kraj (2.0 s)
- Slika: end_card
- Tekst: „Želite ovo u svojoj firmi?“ / „Pišite nam u poruke“
- Glas: „Želite ovo u svojoj firmi? Pišite nam u poruke.“
- Zvuk: ping

## Opis i alt
Doslovno iz opis_nacrt.txt i alt.txt.
