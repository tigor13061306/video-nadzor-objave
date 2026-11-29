"""Dnevna objava na Instagram (@pametnija.firma) i Facebook stranicu "Pametnija firma", pokreće je GitHub Actions.

- Objavljuje svaki folder objave/GGGG-MM-DD_tema/ čiji je datum danas ili ranije,
  a nije upisan u stanje/objavljeno.json (tako se propuštene objave same nadoknade).
- Objava: video.mp4 = Reel; inače 01.jpg, 02.jpg… (jedna slika ili carousel).
- Opis iz opis.txt; red "[Pri objavi uključi AI info]" postaje AI napomena.
- Poslije objave Story "Nova objava" (story.jpg; ako ga nema, pravi se iz 01.jpg ili cover.jpg).
- Danas objavljuje tek od 17:40 po bosanskom vremenu.

Ključ: varijabla okruženja IG_TOKEN (GitHub Secret). Ključ nikad ne ide u adresu ni u log.
"""
import datetime as dt, json, os, re, subprocess, sys, time
from zoneinfo import ZoneInfo
import requests

IG = "17841415178280849"
V = "https://graph.instagram.com/v23.0/"
RAW = "https://raw.githubusercontent.com/tigor13061306/video-nadzor-objave/main/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STANJE = os.path.join(ROOT, "stanje", "objavljeno.json")
AI_RED = "[Pri objavi uključi AI info]"
AI_TEKST = "Fotografije i glas su napravljeni AI alatom."
NAJRANIJE = dt.time(17, 40)
MAX_NADOKNADA_DANA = 7


def log(*a):
    print(*a, flush=True)


class IGApi:
    def __init__(self, token):
        self.h = {"Authorization": "Bearer " + token}

    def get(self, path, **params):
        r = requests.get(V + path, headers=self.h, params=params, timeout=60)
        return r.json()

    def post(self, path, **data):
        r = requests.post(V + path, headers=self.h, data=data, timeout=120)
        return r.json()

    def cekaj(self, cid, maks=300):
        kraj = time.time() + maks
        while time.time() < kraj:
            st = self.get(cid, fields="status_code").get("status_code")
            if st in ("FINISHED", "ERROR", "EXPIRED"):
                return st
            time.sleep(5)
        return "TIMEOUT"


def git(*args):
    subprocess.run(["git", "-C", ROOT] + list(args), check=True)


def push(poruka):
    git("add", "-A", "stanje", "objave")
    if subprocess.run(["git", "-C", ROOT, "diff", "--cached", "--quiet"]).returncode == 0:
        return
    git("commit", "-q", "-m", poruka)
    for _ in range(3):
        if subprocess.run(["git", "-C", ROOT, "push", "-q"]).returncode == 0:
            return
        git("pull", "-q", "--rebase")
    raise SystemExit("git push nije uspio")


def cekaj_javno(url, maks=120):
    kraj = time.time() + maks
    while time.time() < kraj:
        if requests.head(url, timeout=30).status_code == 200:
            return True
        time.sleep(5)
    return False


def opis(folder):
    t = open(os.path.join(folder, "opis.txt"), encoding="utf-8").read().strip()
    t = t.replace(AI_RED, AI_TEKST)
    tagovi = re.findall(r"#\w+", t)
    if len(tagovi) > 5:  # Instagram pravilo: najviše 5
        for tag in tagovi[5:]:
            t = t.replace(" " + tag, "").replace(tag, "")
    return t


def alt_tekst(folder, tekst):
    """Alt tekst za slike (alt.txt u folderu, inače prva rečenica opisa). Pomaže Instagram pretrazi."""
    p = os.path.join(folder, "alt.txt")
    if os.path.exists(p):
        return open(p, encoding="utf-8").read().strip()[:1000]
    prvi = tekst.strip().split("\n")[0]
    return prvi[:300]


def kontejner(api, alt, **params):
    """Pravi kontejner sa alt tekstom; ako ga API ne prihvati, pokuša bez njega."""
    c = api.post(IG + "/media", alt_text=alt, **params) if alt else {}
    if "id" not in c:
        c = api.post(IG + "/media", **params)
    return c


def objavi_folder(api, ime):
    folder = os.path.join(ROOT, "objave", ime)
    base = RAW + "objave/" + ime + "/"
    tekst = opis(folder)
    proba = os.path.exists(os.path.join(folder, "proba.txt"))  # test uvoda: Trial Reel, bez Storyja i Facebooka
    proba_ok, rezultat_proba = False, None
    if os.path.exists(os.path.join(folder, "video.mp4")):
        params = {"media_type": "REELS", "video_url": base + "video.mp4", "caption": tekst, "share_to_feed": "true"}
        if os.path.exists(os.path.join(folder, "cover.jpg")):
            params["cover_url"] = base + "cover.jpg"
        # AI oznaka preko API-ja (is_ai_generated); ako je API ne prihvati, objava ide bez nje (napomena je u opisu)
        ai = os.path.exists(os.path.join(folder, "ai.txt"))
        pokusaji = []
        if proba:  # probni Reel (Trial Reel): vide ga samo ljudi koji ne prate profil; ručno se dijeli pratiocima u aplikaciji
            tp = {k: v for k, v in params.items() if k != "share_to_feed"}
            tp["trial_params"] = json.dumps({"graduation_strategy": "MANUAL"})
            if ai:
                pokusaji.append(dict(tp, is_ai_generated="true"))
            pokusaji.append(tp)
        if ai:
            pokusaji.append(dict(params, is_ai_generated="true"))
        pokusaji.append(params)
        c, proba_greska = {}, ""
        for p in pokusaji:
            c = api.post(IG + "/media", **p)
            if "id" in c:
                proba_ok = "trial_params" in p
                break
            if "trial_params" in p:
                proba_greska = json.dumps(c.get("error", c), ensure_ascii=False)[:300]
        if proba:
            rezultat_proba = "da (Trial Reel)" if proba_ok else "ne, obični Reel: " + proba_greska
            log("probni Reel:", rezultat_proba)
        vrsta, prva = "reel", "cover.jpg"
    else:
        slike = sorted(f for f in os.listdir(folder) if re.fullmatch(r"\d\d\.jpg", f))
        if not slike:
            raise RuntimeError("nema slika (01.jpg…)")
        alt = alt_tekst(folder, tekst)
        if len(slike) == 1:
            c = kontejner(api, alt, image_url=base + slike[0], caption=tekst)
        else:
            djeca = []
            for s in slike:
                d = kontejner(api, alt, image_url=base + s, is_carousel_item="true")
                if "id" not in d:
                    raise RuntimeError("slika %s: %s" % (s, d.get("error", d)))
                djeca.append(d["id"])
            c = api.post(IG + "/media", media_type="CAROUSEL", children=",".join(djeca), caption=tekst)
        vrsta, prva = ("carousel" if len(slike) > 1 else "slika"), slike[0]
    if "id" not in c:
        raise RuntimeError("kontejner: %s" % c.get("error", c))
    st = api.cekaj(c["id"])
    if st != "FINISHED":
        raise RuntimeError("obrada: " + st)
    pub = api.post(IG + "/media_publish", creation_id=c["id"])
    if "id" not in pub:
        raise RuntimeError("objava: %s" % pub.get("error", pub))
    link = api.get(pub["id"], fields="permalink").get("permalink", "")
    log("objavljeno:", ime, vrsta, link)
    r = {"id": pub["id"], "link": link, "vrsta": vrsta, "prva": prva}
    if proba:
        r["proba"] = rezultat_proba
    return r


def story(api, ime, prva):
    folder = os.path.join(ROOT, "objave", ime)
    sp = os.path.join(folder, "story.jpg")
    if not os.path.exists(sp):
        subprocess.run([sys.executable, os.path.join(ROOT, "alati", "napravi_story.py"),
                        os.path.join(folder, prva), sp], check=True)
        push("Story za " + ime)
    url = RAW + "objave/" + ime + "/story.jpg"
    if not cekaj_javno(url):
        return "story.jpg nije javno dostupan"
    # Dva pokušaja: 9.11.2026 Story je pao sa "Media Not Found" (kontejner još nije bio spreman za objavu).
    greska = ""
    for pokusaj in range(2):
        if pokusaj:
            time.sleep(20)
        c = api.post(IG + "/media", image_url=url, media_type="STORIES")
        if "id" not in c:
            greska = "story kontejner: %s" % c.get("error", c)
            continue
        if api.cekaj(c["id"], 120) != "FINISHED":
            greska = "story obrada nije završena"
            continue
        time.sleep(5)
        p = api.post(IG + "/media_publish", creation_id=c["id"])
        if "id" in p:
            return "ok" if not pokusaj else "ok (drugi pokušaj)"
        greska = "story objava: %s" % p.get("error", p)
    return greska


FB_V = "https://graph.facebook.com/v23.0/"


def facebook(ime):
    """Ista objava na Facebook stranicu (ako postoje FB_PAGE_TOKEN i FB_PAGE_ID)."""
    tok, pid = os.environ.get("FB_PAGE_TOKEN", "").strip(), os.environ.get("FB_PAGE_ID", "").strip()
    if not tok or not pid:
        return "preskočeno (nema FB ključa)"
    h = {"Authorization": "Bearer " + tok}
    folder = os.path.join(ROOT, "objave", ime)
    base = RAW + "objave/" + ime + "/"
    tekst = opis(folder)
    try:
        if os.path.exists(os.path.join(folder, "video.mp4")):
            r = requests.post(FB_V + pid + "/videos", headers=h, timeout=300,
                              data={"file_url": base + "video.mp4", "description": tekst}).json()
        else:
            slike = sorted(f for f in os.listdir(folder) if re.fullmatch(r"\d\d\.jpg", f))
            if len(slike) == 1:
                r = requests.post(FB_V + pid + "/photos", headers=h, timeout=120,
                                  data={"url": base + slike[0], "message": tekst}).json()
            else:
                ids = []
                for s in slike:
                    p = requests.post(FB_V + pid + "/photos", headers=h, timeout=120,
                                      data={"url": base + s, "published": "false"}).json()
                    if "id" not in p:
                        return "fb slika %s: %s" % (s, p.get("error", {}).get("message", p))
                    ids.append(p["id"])
                data = {"message": tekst}
                for i, fid in enumerate(ids):
                    data["attached_media[%d]" % i] = json.dumps({"media_fbid": fid})
                r = requests.post(FB_V + pid + "/feed", headers=h, timeout=120, data=data).json()
        return "ok " + r["id"] if "id" in r else "fb: %s" % r.get("error", {}).get("message", r)
    except Exception as e:
        return "fb greška: %s" % e


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        raise SystemExit("Nema IG_TOKEN")
    sada = dt.datetime.now(ZoneInfo("Europe/Sarajevo"))
    danas = sada.date()
    stanje = json.load(open(STANJE, encoding="utf-8")) if os.path.exists(STANJE) else {}
    kandidati = []
    for ime in sorted(os.listdir(os.path.join(ROOT, "objave"))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})_", ime)
        if not m or ime in stanje or not os.path.exists(os.path.join(ROOT, "objave", ime, "opis.txt")):
            continue
        d = dt.date.fromisoformat(m.group(1))
        # posebna objava van rasporeda; odmah.txt može sadržati "HH:MM" = ne prije tog vremena
        fo = os.path.join(ROOT, "objave", ime, "odmah.txt")
        odmah = os.path.exists(fo)
        if odmah:
            mt = re.search(r"(\d{1,2}):(\d{2})", open(fo, encoding="utf-8").read())
            if mt and d == danas and sada.time() < dt.time(int(mt.group(1)), int(mt.group(2))):
                log("posebna objava čeka svoje vrijeme:", ime, mt.group(0))
                continue
        if d > danas or (d == danas and sada.time() < NAJRANIJE and not odmah):
            continue
        if (danas - d).days > MAX_NADOKNADA_DANA:
            log("preskačem staru objavu (više od 7 dana):", ime)
            continue
        kandidati.append(ime)
    if not kandidati:
        log("nema objava za danas")
        return
    api = IGApi(token)
    nedavne = api.get(IG + "/media", fields="caption,permalink", limit=25).get("data", [])
    greske = []
    for ime in kandidati:
        # zaštita od duplog objavljivanja (npr. ako je objavu već objavio Claude sa računara)
        pocetak = opis(os.path.join(ROOT, "objave", ime))[:60]
        vec = next((m for m in nedavne if (m.get("caption") or "").startswith(pocetak)), None)
        if vec:
            log("već objavljeno, samo upisujem:", ime, vec.get("permalink"))
            stanje[ime] = {"link": vec.get("permalink", ""), "vrsta": "?", "story": "?", "naknadno": False, "napomena": "objavljeno van GitHuba"}
            os.makedirs(os.path.dirname(STANJE), exist_ok=True)
            json.dump(stanje, open(STANJE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            push("Upisano: " + ime)
            continue
        try:
            r = objavi_folder(api, ime)
        except Exception as e:
            greske.append("%s: %s" % (ime, e))
            log("GREŠKA", ime, e)
            break  # ne nastavljaj sa ostalim; sljedeće pokretanje pokušava ponovo
        prva = r.pop("prva")
        if "proba" in r:
            r["story"] = r["facebook"] = "preskočeno (probni Reel, test uvoda)"
        else:
            r["story"] = story(api, ime, prva)
            r["facebook"] = facebook(ime)
        log("facebook:", r["facebook"])
        r["vrijeme"] = dt.datetime.now(ZoneInfo("Europe/Sarajevo")).isoformat(timespec="minutes")
        r["naknadno"] = not ime.startswith(danas.isoformat())
        stanje[ime] = r
        os.makedirs(os.path.dirname(STANJE), exist_ok=True)
        json.dump(stanje, open(STANJE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        push("Objavljeno: " + ime)
        log("story:", r["story"])
    if greske:
        raise SystemExit("Greške: " + "; ".join(greske))


if __name__ == "__main__":
    main()
