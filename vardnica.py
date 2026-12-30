import getpass
import itertools
import math
import re
from pathlib import Path



LEET = {
    "@": "a",
    "4": "a",
    "8": "b",
    "3": "e",
    "1": "il",
    "!": "i",
    "0": "o",
    "$": "s",
    "5": "s",
    "7": "t",
    "+": "t",
}
SUFIKSA_ZIMES = "0123456789!@#$%^&*.?"
MAKS_SUFIKSS = 6
MAKS_LEET_POZICIJAS = 10
GADA_SUFIKSS = re.compile(r"(19|20)\d\d")
GADA_VARIANTI = 150
UNLEET = str.maketrans("@4310!$57+8", "aaeioissttb")
MIN_VARDA_GARUMS = 4
VARDNICAS_FAILS = Path(__file__).with_name("100k-most-used-passwords-NCSC.txt")
MAKS_VARDA_RANGS = 10000  # ar visu sarakstu vārdus "atrod" arī nejaušās parolēs


def ielade_vardnicu(cels, kodejums="utf-8", maks_vardu=None):
    vardnica = {}
    with open(cels, encoding=kodejums) as fails:
        for rinda in fails:
            vards = rinda.strip().lower()
            if not vards or vards in vardnica:
                continue
            vardnica[vards] = len(vardnica) + 1
            if maks_vardu is not None and len(vardnica) >= maks_vardu:
                break
    return vardnica


def _lielo_burtu_variacijas(teksts):
    lielie = sum(1 for z in teksts if z.isupper())
    mazie = sum(1 for z in teksts if z.islower())
    if lielie == 0:
        return 1
    if mazie == 0 or (lielie == 1 and (teksts[0].isupper() or teksts[-1].isupper())):
        return 2
    return sum(math.comb(lielie + mazie, i) for i in range(1, min(lielie, mazie) + 1))


def _leet_variacijas(pamats, kandidats):
    aizvietotie = {}
    for orig, jauns in zip(pamats, kandidats):
        if orig.lower() != jauns:
            paris = (orig, jauns)
            aizvietotie[paris] = aizvietotie.get(paris, 0) + 1
    variacijas = 1
    for (orig, jauns), s in aizvietotie.items():
        u = sum(1 for o, k in zip(pamats, kandidats) if o.lower() == k == jauns)
        if u == 0:
            variacijas *= 2
        else:
            variacijas *= sum(math.comb(s + u, i) for i in range(1, min(s, u) + 1))
    return variacijas


def _sufiksa_variacijas(sufikss):
    if not sufikss:
        return 1
    if GADA_SUFIKSS.fullmatch(sufikss):
        return GADA_VARIANTI
    if sufikss.isdigit():
        return 10 ** len(sufikss)
    return len(SUFIKSA_ZIMES) ** len(sufikss)


def _kandidati(pamats):
    iespejas = []
    leet_pozicijas = 0
    for z in pamats:
        varianti = [z.lower()]
        if z in LEET and leet_pozicijas < MAKS_LEET_POZICIJAS:
            varianti.extend(LEET[z])
            leet_pozicijas += 1
        iespejas.append(varianti)
    for kombinacija in itertools.product(*iespejas):
        yield "".join(kombinacija)


def parbaudi_vardnicu(parole, vardnica):
    if not vardnica:
        return {
            "statuss": "nav_zinams",
            "vards": None,
            "rangs": None,
            "noteikumi": [],
            "minejumi": None,
            "vardi_parole": [],
            "kluda": "vardnica ir tukša",
        }

    vardi_parole = atrod_vardus(parole, vardnica)
    labakais = None
    for garums in range(0, min(MAKS_SUFIKSS, len(parole) - 1) + 1):
        sufikss = parole[len(parole) - garums:]
        if any(z not in SUFIKSA_ZIMES for z in sufikss):
            break
        pamats = parole[:len(parole) - garums]
        burti = _lielo_burtu_variacijas(pamats)
        beigas = _sufiksa_variacijas(sufikss)
        for kandidats in _kandidati(pamats):
            rangs = vardnica.get(kandidats)
            if rangs is None:
                continue
            leet = _leet_variacijas(pamats, kandidats)
            minejumi = rangs * burti * leet * beigas
            if labakais is None or minejumi < labakais["minejumi"]:
                noteikumi = []
                if burti > 1:
                    noteikumi.append("lielie_burti")
                if leet > 1:
                    noteikumi.append("leet")
                if garums > 0:
                    noteikumi.append("sufikss")
                labakais = {
                    "statuss": "atrasts",
                    "vards": kandidats,
                    "rangs": rangs,
                    "noteikumi": noteikumi,
                    "minejumi": minejumi,
                    "vardi_parole": vardi_parole,
                    "kluda": None,
                }

    if labakais is not None:
        return labakais
    return {
        "statuss": "nav_atrasts",
        "vards": None,
        "rangs": None,
        "noteikumi": [],
        "minejumi": None,
        "vardi_parole": vardi_parole,
        "kluda": None,
    }


def atrod_vardus(parole, vardnica):
    """Atrod vārdus jebkurā paroles vietā, atgriež [(sākums, beigas), ...]."""
    gabali = []
    varianti = [parole.lower(), parole.lower().translate(UNLEET)]

    i = 0
    while i < len(parole):
        beigas = 0
        for j in range(i + MIN_VARDA_GARUMS, len(parole) + 1):  # garākais vārds, kas sākas pozīcijā i
            for t in varianti:
                vards = t[i:j]
                if vards in vardnica and vardnica[vards] <= MAKS_VARDA_RANGS:
                    beigas = j
        if beigas:
            gabali.append((i, beigas))
            i = beigas
        else:
            i += 1

    return gabali


if __name__ == "__main__":
    vardnica = ielade_vardnicu(VARDNICAS_FAILS)
    parole = getpass.getpass("Ievadi paroli: ")
    print(parbaudi_vardnicu(parole, vardnica))