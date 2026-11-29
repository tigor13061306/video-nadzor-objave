# PROMPT: Reel 2026-12-09_odlazak-pristupi (@pametnija.firma)

Stub: sigurnost firme · cta: komentar · cilj 20-24 s (najviše 28 s).
Na ekranu SAMO doslovni tekst iz ovog prompta. Bez dodatnog teksta, logotipa i lica.

## Zajedničko (kao objave/2026-11-25_ai-zadatak/prompt.md)
- 1080x1920, 30 fps, prelaz 4 frejma; boje #0E1A2B / #22C3E6 / crvena #EB5757 / zelena / bijela; font Inter; oznaka @pametnija.firma gore lijevo (scene 1-5).
- Glas: gemini-3.8-flash-tts, glas algieba, stil A iz pravila/mediji.md; po sceni jedna rečenica iz glas.txt -> materijal/pf/glas/2026-12-09_odlazak-pristupi_N.wav; obrada kao u alati/priprema.py.
- Trajanje scene = max(plan, glas + 0.4 s) (uskladi lead=0.1, pad=0.3). Titl: cflow (2-4 riječi). Slam ulazi u 0.0 s (135 % -> 100 % za 0.18 s).
- Fotke: 1 nova (fotke.json): AI_pf_odlazak_sto2.jpg; postojeća AI_pf_serverska.jpg.
- Cover: kadar iz 1. sekunde. Muzika: alati/muzika.py (seed = datum).
- Kuka: konkretan trenutak (mjesec poslije odlaska) + šta je pošlo po zlu (VPN radi) + rizik; obećanje u prve 3 s („3 koraka, isti dan“), ispunjeno u scenama 3-5.

## Scene

### Scena 1: Kuka (plan 2.2 s)
- Slika: AI_pf_odlazak_sto2.jpg, zum 100->122 %, tamno 45 %
- Tekst: „VPN: aktivan“ crveno 120 px y470 (0.0 s); „30 dana poslije odlaska“ bijelo 74 px y640 (0.6 s); „3 koraka, isti dan“ tirkizno 58 px y800 (1.2 s)
- Glas: „Kolega je otišao prije mjesec dana. Njegov VPN pristup još radi.“
- Zvuk: alarm 0.0, whoosh 0.6

### Scena 2: Rizik (plan 2.0 s)
- Slika: mreža
- Tekst: „Još otvoreno“ crveno 100 px y420; crvene pločice „Mail“, „ERP“, „VPN“, „Dijeljeni folderi“ (od 0.3 s, svakih 0.15 s); „primjer“ sivo 40 px y930 (1.2 s)
- Glas: „Često ostaju otvoreni i mail, ERP i dijeljeni folderi.“
- Zvuk: pop, 4x tick

### Scena 3: Korak 1 (plan 2.2 s)
- Slika: AI_pf_serverska.jpg, zum 105->130 %, tamno 50 %
- Tekst: „1  Isti dan“ tirkizno 100 px y440; koraci „Mail ugašen“, „ERP ugašen“, „VPN ugašen“ (od 0.3 s, svakih 0.45 s, zelena kvačica)
- Glas: „Prvo: mail, ERP i VPN gasite istog dana.“
- Zvuk: whoosh, 3x tick

### Scena 4: Korak 2 (plan 2.0 s)
- Slika: mreža
- Tekst: „2  Zajedničke lozinke“ tirkizno 84 px y400; kartice „Wi-Fi mreža“, „Administratorski nalozi“, „Portali dobavljača“ (od 0.3 s, svakih 0.4 s)
- Glas: „Drugo: promijenite zajedničke lozinke koje je znao.“
- Zvuk: pop, 3x tick

### Scena 5: Korak 3 (plan 2.2 s)
- Slika: mreža
- Tekst: gore „3  Lista pristupa“ / „za svakog zaposlenog“; iste 4 pločice crvene, od 1.1 s zelene „Mail ✓“, „ERP ✓“, „VPN ✓“, „Dijeljeni folderi ✓“; „Odlazak: sve zatvoreno“ zeleno 56 px y900 (1.1 s)
- Glas: „Treće: za svakog zaposlenog vodite listu pristupa.“
- Zvuk: pop, ping (1.1 s)

### Scena 6: Kraj (2.0 s)
- Slika: end_card
- Tekst: „Koliko dana ostaje pristup?“ / „Napišite u komentar“
- Glas: „Koliko dana kod vas ostaje pristup? Napišite u komentar.“
- Zvuk: ping

## Opis i alt
Doslovno iz opis_nacrt.txt i alt.txt.
