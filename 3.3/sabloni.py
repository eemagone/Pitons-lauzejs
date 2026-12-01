import re, math, datetime, unittest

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
    pass

def datumi(parole):
    pass

def unleet(parole):
    pass

def vardnica(parole):
    pass



def analize(parole):
    pass

def sadalitajs(parole):
    pass

detektori = [atkartojumi, seciba, klaviatura, datumi, vardnica]

print(seciba("xab123"))