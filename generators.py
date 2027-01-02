import math
import secrets
import string
import sys
from pathlib import Path

VARDU_FAILS = Path(__file__).with_name("eff_large_wordlist.txt")
SIMBOLI = "!@#$%^&*()-_=+[]{}?"


def ielade_vardus(cels=VARDU_FAILS):
    """Ielādē vārdus no EFF formāta ('11111\\tvārds') vai faila ar vienu vārdu rindā."""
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


def genere_parolfrazi(vardi=None, vardu_skaits=5, atdalitajs="-", cels=VARDU_FAILS):
    """Ģenerē kriptogrāfiski nejaušu paroļfrāzi, izmantojot secrets."""
    if vardu_skaits < 1:
        return {
            "statuss": "nav_zinams",
            "veids": "parolfraze",
            "parole": None,
            "vardi": [],
            "biti": None,
            "kluda": "vārdu skaitam jābūt vismaz 1",
        }

    if vardi is None:
        try:
            vardi = ielade_vardus(cels)
        except OSError as kluda:
            return {
                "statuss": "nav_zinams",
                "veids": "parolfraze",
                "parole": None,
                "vardi": [],
                "biti": None,
                "kluda": str(kluda),
            }

    if len(vardi) < 2:
        return {
            "statuss": "nav_zinams",
            "veids": "parolfraze",
            "parole": None,
            "vardi": [],
            "biti": None,
            "kluda": "vārdu saraksts ir pārāk mazs",
        }

    izveletie = [secrets.choice(vardi) for _ in range(vardu_skaits)]
    parole = atdalitajs.join(izveletie)
    biti = round(vardu_skaits * math.log2(len(vardi)), 2)

    return {
        "statuss": "generets",
        "veids": "parolfraze",
        "parole": parole,
        "vardi": izveletie,
        "biti": biti,
        "kluda": None,
    }


def genere_paroli(garums=16, ar_simboliem=True):
    """Ģenerē kriptogrāfiski nejaušu paroli, izmantojot secrets."""
    if garums < 4:
        return {
            "statuss": "nav_zinams",
            "veids": "nejausa_parole",
            "parole": None,
            "biti": None,
            "kluda": "paroles garumam jābūt vismaz 4",
        }

    grupas = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if ar_simboliem:
        grupas.append(SIMBOLI)

    kopa = "".join(grupas)
    # Garantē vismaz vienu zīmi no katras grupas
    zimes = [secrets.choice(g) for g in grupas]
    zimes += [secrets.choice(kopa) for _ in range(garums - len(zimes))]
    secrets.SystemRandom().shuffle(zimes)

    parole = "".join(zimes)
    biti = round(garums * math.log2(len(kopa)), 2)

    return {
        "statuss": "generets",
        "veids": "nejausa_parole",
        "parole": parole,
        "biti": biti,
        "kluda": None,
    }


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Paroļfrāze:", genere_parolfrazi())
    print("Nejauša parole:", genere_paroli())