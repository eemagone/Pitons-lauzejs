import re
from .kaimini import KAIMINI

DATUMS = re.compile(
    r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}"                              # 12.05.1999
    r"|(?:0[1-9]|[12]\d|3[01])(?:0[1-9]|1[0-2])(?:(?:19|20)\d\d)?"   # 1205, 12051999
    r"|(?:19|20)\d\d"                                                # 1999
)

def atkartojumi(parole):
    gabali = []

    i = 0
    while i < len(parole):
        atradu = False
        for L in range(1, (len(parole) - i) // 2 + 1):
            pamats = parole[i:i + L]
            if pamats == parole[i + L:i + 2 * L]:
                j = i + 2 * L
                while parole[j:j + L] == pamats: #parbaudam vai atkartosana neturpinas
                    j += L
                if j - i >= 3:  # divi vienadi burti (hello) vel nav sablons
                    gabali.append((i, j))
                    i = j
                    atradu = True
                    break
        if not atradu:
            i += 1

    return gabali

def seciba(parole):
    gabali = []

    i = 0
    while i < len(parole) - 1:
        d = ord(parole[i + 1]) - ord(parole[i])
        if d == 1 or d == -1:
            j = i + 1
            while j + 1 < len(parole) and ord(parole[j + 1]) - ord(parole[j]) == d:
                j += 1
            if j - i + 1 >= 3:
                gabali.append((i, j + 1))
                i = j + 1
                continue
        i += 1

    return gabali

def klaviatura(parole):
    p = parole.lower()
    gabali = []

    i = 0
    while i < len(p):
        j = i
        while j + 1 < len(p) and p[j + 1] in KAIMINI.get(p[j], ()):
            j += 1
        if j - i + 1 >= 3:
            gabali.append((i, j + 1))
            i = j + 1
        else:
            i += 1

    return gabali

def datumi(parole):
    return [m.span() for m in DATUMS.finditer(parole)]

def analize(parole):
    atrasti = []
    for d in detektori:
        for s, b in d(parole):
            atrasti.append((s, b, d.__name__))
    return atrasti

def parbaudi_sablonus(parole):
    atrasti = analize(parole)  # [(sakums, beigas, veids), ...]
    return {
        "statuss": "atrasts" if atrasti else "nav_atrasts",
        "sabloni": atrasti,
        "kluda": None,
    }

def sadalitajs(parole):
    pozicijas = [None] * len(parole)
    for g in sorted(analize(parole), key=lambda g: g[0] - g[1]):
        s, b, _ = g
        if all(p is None for p in pozicijas[s:b]):
            pozicijas[s:b] = [g] * (b - s)

    gabali = []
    i = 0
    while i < len(parole):
        if pozicijas[i]:
            _, b, veids = pozicijas[i]
        else:
            b = i
            while b < len(parole) and pozicijas[b] is None:
                b += 1
            veids = "nejauss"
        gabali.append((parole[i:b], veids))
        i = b

    return gabali

detektori = [atkartojumi, seciba, klaviatura, datumi]

