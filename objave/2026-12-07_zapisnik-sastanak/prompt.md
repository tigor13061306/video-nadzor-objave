# PROMPT: Reel 2026-12-07_zapisnik-sastanak (@pametnija.firma)

Stub: AI u poslu · cta: poruke · cilj 20-24 s (najviše 28 s).
Na ekranu SAMO doslovni tekst iz ovog prompta. Bez dodatnog teksta, logotipa i lica.

## Zajedničko (kao objave/2026-11-25_ai-zadatak/prompt.md)
- 1080x1920, 30 fps, prelaz 4 frejma; boje #0E1A2B / #22C3E6 / crvena #EB5757 / bijela; font Inter; oznaka @pametnija.firma gore lijevo (scene 1-5).
- Glas: gemini-3.8-flash-tts, glas algieba, stil A iz pravila/mediji.md; po sceni jedna rečenica iz glas.txt -> materijal/pf/glas/2026-12-07_zapisnik-sastanak_N.wav; obrada kao u alati/priprema.py (rez tišine, stop_duration=0.28, atempo=1.1).
- Trajanje scene = max(plan, glas + 0.4 s) (uskladi lead=0.1, pad=0.3). Glas počinje 0.1 s poslije početka scene.
- Titl: cflow (2-4 riječi, bijelo na crnoj traci, označene riječi tirkizno).
- Udarni tekst (slam) ulazi u 0.0 s scene sa skalom 135 % -> 100 % za 0.18 s.
- Fotke: 2 nove (fotke.json): AI_pf_sala_sastanak2.jpg, AI_pf_sastanak_laptop2.jpg.
- Cover: kadar iz 1. sekunde. Muzika: alati/muzika.py (seed = datum), efekti iz animacija.sfx_sound.
- Kuka (statistika 21.-27.11.): konkretan trenutak + šta je pošlo po zlu + posljedica; obećanje u prve 3 s („AI to zapiše umjesto vas“), ispunjeno u scenama 3-5.

## Scene

### Scena 1: Kuka (plan 2.2 s)
- Slika: AI_pf_sala_sastanak2.jpg, zum 100->122 %, tamno 45 %
- Tekst: „Sastanak: ponedjeljak“ bijelo 96 px y430 (dva reda) (0.0 s); „Petak: čiji je zadatak?“ crveno 88 px y680 (0.6 s); „AI to zapiše umjesto vas“ tirkizno 58 px y850 (1.2 s)
- Glas: „Sastanak uprave u ponedjeljak. U petak niko ne zna čiji je zadatak.“
- Zvuk: whoosh 0.0, alarm 0.6

### Scena 2: Posljedica (plan 2.0 s)
- Slika: mreža
- Tekst: „Bez zapisnika“ bijelo 100 px y380; crvene kartice „Šta je odlučeno?“, „Ko to radi?“, „Do kada?“ (od 0.3 s, svakih 0.4 s)
- Glas: „Zaključci ostanu u glavama, a zadaci nemaju vlasnika.“
- Zvuk: pop, 3x tick

### Scena 3: Rješenje (plan 2.2 s)
- Slika: AI_pf_sastanak_laptop2.jpg, zum 150->170 % na blok i spikerfon (fx 0.75, fy 0.62; logotip laptopa van kadra), tamno 50 %
- Tekst: „Snimak → zapisnik“ tirkizno 96 px y520; koraci „Snimak sastanka“, „Prepis“, „Zapisnik“ (od 0.4 s, svakih 0.45 s, zelena kvačica)
- Glas: „Vještačka inteligencija od snimka sastanka napravi zapisnik.“
- Zvuk: whoosh, 3x tick

### Scena 4: Zapisnik (plan 2.4 s)
- Slika: mreža
- Tekst: gore „Zapisnik“ / „primjer“; numerisane kartice „Ponuda za tender · Nabavka · 10.12.“, „Budžet za 2027. · Finansije · 15.12.“, „Novi dobavljač · Logistika · 18.12.“ (od 0.3 s, svakih 0.4 s)
- Glas: „Izdvoji zaključke, zadatke, odgovorne osobe i rokove.“
- Zvuk: pop, 3x tick

### Scena 5: Podsjetnik (plan 2.2 s)
- Slika: mreža + telefon 08:00
- Tekst: gore „Podsjetnik“ / „prije roka“; obavještenja „Ponuda za tender“ / „Rok sutra · Nabavka“ (0.3 s) i „Budžet za 2027.“ / „Rok za 3 dana · Finansije“ (1.0 s)
- Glas: „Svaki zadatak dobije podsjetnik prije roka.“
- Zvuk: pop, ping, ping

### Scena 6: Kraj (2.0 s)
- Slika: end_card
- Tekst: „Želite ovo u svojoj firmi?“ / „Pišite nam u poruke“
- Glas: „Želite ovo u svojoj firmi? Pišite nam u poruke.“
- Zvuk: ping

## Opis i alt
Doslovno iz opis_nacrt.txt (postaje opis.txt kad je video sa glasom gotov) i alt.txt.
