import itertools
import time
import math

KOPAS = {
    "1": "abcdefghijklmnopqrstuvwxyz",
    "2": "abcdefghijklmnopqrstuvwxyz0123456789",
    "3": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "4": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    "5": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-_=+[]{}|;:,.<>/?~`'\\\" ",
}

uzbruceja_atrums = 10**10


def nosaka_kopu(parole):
    for simboli in sorted(KOPAS.values(), key=len):
        visas_der = True
        for c in parole:
            if c not in simboli:
                visas_der = False
        if visas_der:
            return simboli


def paroles_meginajumi(parole, simboli, max_garums):
    meginajumi = 0
    atrada = False
    atrasta_parole = ""
    start = time.time()

    for garums in range(1, max_garums + 1):
        for minejums in itertools.product(simboli, repeat=garums):
            meginajumi += 1
            mybparole = "".join(minejums)
            if mybparole == parole:
                atrada = True
                atrasta_parole = mybparole
                break
        if atrada:
            break

    laiks = time.time() - start

    return atrada, atrasta_parole, meginajumi, laiks


def atslegtelpa(simboli, garums):
    max_meginajumi = 0
    for i in range(1, garums + 1):
        max_meginajumi += len(simboli) ** i
    return max_meginajumi


def novertejums(parole):
    simboli = nosaka_kopu(parole)
    if not parole or simboli is None:
        return {
            "statuss": "nav_zinams",
            "atslegtelpa": None,
            "biti": None,
            "laiks_s": None,
            "atrums": uzbruceja_atrums,
            "ir_novertejums": True,
            "kluda": "parole ir neatbalstita zime" if parole else "parole ir tuksa",
        }
    garums = len(parole)
    telpa = atslegtelpa(simboli, garums)
    return {
        "statuss": "aprekinats",
        "atslegtelpa": telpa,
        "biti": math.log2(telpa),
        "laiks_s": telpa / uzbruceja_atrums,
        "atrums": uzbruceja_atrums,
        "ir_novertejums": True,
        "kluda": None,
    }