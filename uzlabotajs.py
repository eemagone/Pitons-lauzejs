import re
import secrets
import string
import sys
from pathlib import Path

VARDU_FAILS = Path(__file__).with_name("eff_large_wordlist.txt")
ATDALITAJI = "-_!#?+"
SIMBOLI = "!@#$%^&*()-_=+[]{}?"

LATVIESU_UZ_ASCII = str.maketrans(
    "āčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ",
    "acegiklnsuzACEGIKLNSUZ",
)

def ielade_vardus(cels=VARDU_FAILS):
    #Ielādē vārdus no EFF formāta 
    vardi = []
    redzeti = set()
    with open(cels, encoding="utf-8") as fails:
        for rinda in fails:
            dalas = rinda.strip().split()
            if not dalas:
                continue
            vards = dalas[1].lower() if len(dalas) >= 2 and dalas[0].isdigit() else dalas[0].lower()
            if vards and vards not in redzeti:
                redzeti.add(vards)
                vardi.append(vards)
    return vardi


def normalizet_ascii(teksts):
    #Pārvērš latviešu burtus uz ASCII
    atlautas = set(string.ascii_letters + string.digits + SIMBOLI)
    tirs = teksts.translate(LATVIESU_UZ_ASCII)
    return "".join(z for z in tirs if z in atlautas)


def notiri_vajas_beigas(parole):
    #Noņem viegli uzminamas beigas (piem., 123, 2024, !!!) un garus atkārtojumus
    izmainas = []
    rezultats = parole

    bez_beigam = re.sub(r"[\d!@#$%^&*.?]+$", "", rezultats) # norāda ciparus (\d) un simbolus; + atrod 1+ pēc kārtas teksta beigās ($) un izdzēš ("")
    if bez_beigam != rezultats:
        izmainas.append("noņemtas paredzamas ciparu/simbolu beigas")
        rezultats = bez_beigam

    bez_atkartojumiem = re.sub(r"(.)\1{2,}", r"\1\1", rezultats) # iegaumē 1 zīmi kā \1; \1{2,} atrod 3+ vienādas zīmes pēc kārtas un saīsina uz 2 (\1\1)
    if bez_atkartojumiem != rezultats:
        izmainas.append("saīsināti vienādu zīmju atkārtojumi")
        rezultats = bez_atkartojumiem

    return rezultats, izmainas


def salauz_kodolu(kodols):
    #Salauž vienkāršu vārdu, vidū ievietojot nejaušu simbolu un ciparu (nevis naivu leet)
    if not kodols:
        return ""
    vidus = max(1, len(kodols) // 2)
    ielikums = secrets.choice(SIMBOLI) + secrets.choice(string.digits)
    sadalits = kodols[:vidus] + ielikums + kodols[vidus:]
    # Pārliecinās, ka ir gan lielais, gan mazais burts
    if not any(z.isupper() for z in sadalits):
        sadalits = sadalits[0].upper() + sadalits[1:]
    return sadalits


def uzlabo_paroli(parole, min_garums=18, vardi=None, cels=VARDU_FAILS):
    #Izveido būtiski stiprāku esošās paroles variantu, izmantojot secrets
    if not parole:
        return {
            "statuss": "nav_zinams",
            "sakotneja": parole,
            "uzlabota": None,
            "izmainas": [],
            "kluda": "parole ir tukša",
        }

    if vardi is None:
        try:
            vardu_saraksts = ielade_vardus(cels)
        except OSError as kluda:
            return {
                "statuss": "nav_zinams",
                "sakotneja": parole,
                "uzlabota": None,
                "izmainas": [],
                "kluda": str(kluda),
            }
    else:
        vardu_saraksts = vardi

    if len(vardu_saraksts) < 2:
        return {
            "statuss": "nav_zinams",
            "sakotneja": parole,
            "uzlabota": None,
            "izmainas": [],
            "kluda": "vārdu saraksts ir pārāk mazs",
        }

    izmainas = []

    ascii_parole = normalizet_ascii(parole)
    if ascii_parole != parole:
        izmainas.append("pielāgota ASCII zīmju kopai")

    kodols, tirisanas_izmainas = notiri_vajas_beigas(ascii_parole)
    izmainas.extend(tirisanas_izmainas)

    dalas = []
    if kodols:
        dalas.append(salauz_kodolu(kodols))
        izmainas.append("salauzts vārda kodols ar nejaušu ielikumu")
    else:
        izmainas.append("sākotnējā parole bija pārāk paredzama, aizstāta ar nejaušu pamatu")

    # Pievieno 2 kriptogrāfiski nejaušus vārdus īstai entropijai
    jaunie_vardi = [secrets.choice(vardu_saraksts) for _ in range(2)]
    jaunie_vardi[0] = jaunie_vardi[0].capitalize()
    dalas.extend(jaunie_vardi)
    izmainas.append("pievienoti 2 nejauši vārdi ar secrets")

    atdalitajs = secrets.choice(ATDALITAJI)
    uzlabota = atdalitajs.join(dalas)

    # Garantē visas 4 zīmju grupas (mazie, lielie, cipari, simboli)
    if not any(z.islower() for z in uzlabota):
        uzlabota += secrets.choice(string.ascii_lowercase)
    if not any(z.isupper() for z in uzlabota):
        uzlabota += secrets.choice(string.ascii_uppercase)
    if not any(z.isdigit() for z in uzlabota):
        uzlabota += secrets.choice(string.digits)
    if not any(z in SIMBOLI for z in uzlabota):
        uzlabota += secrets.choice(SIMBOLI)

    # Garantē minimālo garumu
    kopa = string.ascii_letters + string.digits + SIMBOLI
    while len(uzlabota) < min_garums:
        uzlabota += secrets.choice(kopa)

    return {
        "statuss": "uzlabots",
        "sakotneja": parole,
        "uzlabota": uzlabota,
        "izmainas": izmainas,
        "kluda": None,
    }


def salidzini_uzlabojumu(sakotneja, uzlabota, bf_funkcija):
    #Pārbauda ar brute-force funkciju, vai uzlabotās paroles uzlaušanas laiks tiešām pieauga.
    pirms = bf_funkcija(sakotneja)
    pec = bf_funkcija(uzlabota)

    laiks_pirms = pirms.get("laiks_s")
    laiks_pec = pec.get("laiks_s")
    pieradits = (
        laiks_pirms is not None
        and laiks_pec is not None
        and laiks_pec > laiks_pirms
    )

    return {
        "statuss": "parbaudits" if pieradits else "nav_pieradits",
        "uzlabojums_pieradits": pieradits,
        "biti_pirms": pirms.get("biti"),
        "biti_pec": pec.get("biti"),
        "laiks_pirms_s": laiks_pirms,
        "laiks_pec_s": laiks_pec,
        "kluda": None,
    }


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for paraugs in ("password123", "kakis2024", "aaaaaa", "123456"):
        print(uzlabo_paroli(paraugs))