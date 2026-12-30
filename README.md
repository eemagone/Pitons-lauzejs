VARDNICA.PY - PAROLES PĀRBAUDE PRET BIEŽAJĀM PAROLĒM
=====================================================
 
1. KAS TAS IR
-------------
Modulis pārbauda, vai lietotāja parole ir iepriekš paredzama: vai tā ir bieži
lietota parole vai parole ar tipiskiem pārveidojumiem (lielie burti, leet
aizvietojumi, cipari un simboli beigās).
 
Modulis nenosaka, ka parole ir stipra. "Nav atrasts" nozīmē tikai to, ka parole
nav šajā sarakstā.
 
Rezultāts ir MINĒJUMU SKAITS: cik minējumos uzbrucējs, kas izmanto šo sarakstu,
nonāktu līdz parolei. Tas ir novērtējums, nevis izmērīts uzlaušanas laiks.
 
 
2. DATU AVOTS
-------------
Paroļu saraksts ir fails 100k-most-used-passwords-NCSC.txt no SecLists
kolekcijas:
https://github.com/danielmiessler/SecLists/tree/master/Passwords/Common-Credentials/100k-most-used-passwords-NCSC.txt

 
Faila nosaukums norāda uz Lielbritānijas Nacionālo kiberdrošības centru (NCSC).
Licenci un lietošanas nosacījumus skatīt SecLists repozitorija LICENSE failā.
 
Faila īpašības (pārbaudīts 2026-12-01):
  - 99 840 rindas, UTF-8 kodējums
  - pēc dublikātu apvienošanas (Password un password): 97 746 unikāli ieraksti
  - ieraksti ir sakārtoti pēc popularitātes: 123456, 123456789, qwerty, password...
  - saraksts ir globāls (nav latviešu valodas), un tajā ir arī vulgāri vārdi,
    jo tās ir īstu lietotāju paroles
 
 
3. PRASĪBAS
-----------
Python 3.8 vai jaunāks (tiek izmantots math.comb). Tikai standarta bibliotēka:
 
  itertools  leet kandidātu veidošana
  math       variāciju skaita aprēķins
  re         gada sufiksa atpazīšana
  getpass    paroles ievade bez rādīšanas (tikai palaišana no termināļa)
  pathlib    vārdnīcas faila atrašana blakus modulim
 
Paroļu datus modulis nesatur. Tie nāk tikai no teksta faila.
 
 
 
4. REZULTĀTA FORMĀTS
--------------------
parbaudi_vardnicu vienmēr atgriež dict ar tām pašām atslēgām:
 
  {"statuss":   "atrasts" / "nav_atrasts" / "nav_zinams",
   "vards":     atrastais pamatvārds vai None,
   "rangs":     vārda vieta sarakstā (1 = populārākais) vai None,
   "noteikumi": saraksts: "lielie_burti", "leet", "sufikss",
   "minejumi":  minējumu skaits vai None,
   "vardi_parole": paroles daļas, kas ir bieži vārdi: [(sākums, beigas), ...],
   "kluda":     teksts, ja nav zināms, citādi None}
 
  atrasts      pamatvārds atrasts sarakstā
  nav_atrasts  visa parole neatbilst nevienam vārdam (tas NENOZĪMĒ, ka parole ir
               stipra; vārdi tās daļās ir atslēgā vardi_parole)
  nav_zinams   pārbaudi nevarēja veikt (piemēram, saraksts ir tukšs)
 
Svarīgākā vērtība ir minejumi. Statuss "atrasts" ar milzīgu minējumu skaitu vēl
nenozīmē vāju paroli. Gala verdiktu nosaka BRAIN pēc minējumu skaita.
 
 
5. KODA LOĢIKA SOLI PA SOLIM
----------------------------
 
5.1. ielade_vardnicu(cels, kodejums="utf-8", maks_vardu=None)
  Nolasa failu rindu pa rindai. Katru rindu notīra un pārvērš mazajos burtos.
  Tukšas rindas un jau redzētus vārdus izlaiž. Katrs jauns vārds saņem rangu
  len(vardnica) + 1, tātad savu kārtas numuru starp unikālajiem vārdiem.
 
  Rezultāts ir dict: vārds -> rangs. Rangs tiek NOLASĪTS no faila kārtības,
  nevis aprēķināts. Tāpēc rangam ir jēga tikai tad, ja fails ir sakārtots
  pēc popularitātes.
 
5.2. parbaudi_vardnicu(parole, vardnica)
  Ja vārdnīca ir tukša, atgriež nav_zinams.
 
  A) Sagriež beigas. Cikls garums = 0, 1, 2 ... nogriež pa vienai zīmei no
     paroles beigām, kamēr tie ir cipari vai simboli (SUFIKSA_ZIMES), ne vairāk
     kā 6 (MAKS_SUFIKSS). Katram griezumam rodas pamats un sufikss.
     Piemērs P@ssw0rd2024: pamats P@ssw0rd, sufikss 2024.
 
  B) Izveido kandidātus (_kandidati). Katrai pamata zīmei: tā pati zīme
     mazajā burtā, un, ja tā ir leet zīme (tabula LEET), arī tās burti.
     P@ssw0rd dod: p@ssw0rd, password, p@ssword, passw0rd.
     Leet alternatīvas izmanto tikai pirmajām 10 šādām zīmēm
     (MAKS_LEET_POZICIJAS).
 
  C) Meklē sarakstā: vardnica.get(kandidats). Ja ir, atrod rangu.
 
  D) Aprēķina minējumus:
     minējumi = rangs x lielie burti x leet x sufikss
 
  E) Izvēlas LĒTĀKO (mazāko minējumu skaitu). Vienu paroli var sadalīt
     vairākos veidos, un uzbrucējs izmantotu lētāko.
 
5.3. Reizinātāji
  Lielie burti (_lielo_burtu_variacijas)
    - nav lielo burtu: x1
    - tikai pirmais vai pēdējais burts ir liels, vai visi ir lieli: x2
    - citādi: summa C(n, i) pa i = 1..min(lielie, mazie), n = lielie + mazie
 
  Leet (_leet_variacijas)
    Katram aizvietotajam zīmju pārim (piemēram, @ -> a): ja pamatā nav
    neaizvietotu šāda burta, x2; citādi summa C(s + u, i), kur s ir aizvietoto,
    bet u neaizvietoto šāda burta skaits.
 
  Sufikss (_sufiksa_variacijas)
    - nav sufiksa: x1
    - gads 19xx vai 20xx: x150 (GADA_VARIANTI)
    - tikai cipari: 10 ^ garums
    - citādi (cipari un simboli): 20 ^ garums

5.4. atrod_vardus(parole, vardnica)
  Meklē vārdus jebkurā paroles vietā, arī ar leet aizvietojumiem. Atgriež
  sarakstu ar pozīcijām [(sākums, beigas), ...], tukšu, ja nekā nav.
  Ja der vairāki vārdi, izvēlas garāko. Piemērs: dragon!x9 dod [(0, 6)], tas ir,
  dragon. parbaudi_vardnicu šo sarakstu atgriež atslēgā vardi_parole.

  Izmanto tikai vārdus ar rangu līdz 10000 (MAKS_VARDA_RANGS) un vismaz 4 zīmes
  garus (MIN_VARDA_GARUMS), citādi vārdus "atrastu" arī nejaušās parolēs.
  Minējumu skaitu šī funkcija neaprēķina.


6. PIEMĒRS (pārbaudīts ar šo sarakstu)
--------------------------------------
P@ssw0rd2024:
  pamats P@ssw0rd, sufikss 2024, atrasts password (rangs 4)
  lielie burti x2 (tikai P), leet x4 (@ -> a x2, 0 -> o x2), gads x150
  minējumi = 4 x 2 x 4 x 150 = 4800
 
Citi rezultāti:
  password        rangs 4, minējumi 4
  Password        minējumi 8
  password2024    minējumi 600
  Dragon!         dragon, rangs 20, minējumi 800
  iloveyou        rangs 14, minējumi 14
  Tr0ub4dor&3     nav_atrasts
  xq7Zk!d9Qm#2    nav_atrasts
 
 
7. IEROBEŽOJUMI
---------------
  - parbaudi_vardnicu atrod tikai VIENU vārdu ar leet, lielajiem burtiem un beigu
    cipariem vai simboliem. Vārdus paroles vidū atrod atrod_vardus, bet minējumu
    skaitā tie netiek ieskaitīti.
  - "Nav atrasts" nenozīmē stipru paroli. Verdiktu veido kopā ar brute-force
    (entropijas), šablonu un HIBP moduļiem.
  - Sufiksa reizinātājs ir augšējā robeža (piemēram, 10 ^ garums cipariem).
    Īsts uzbrucējs biežos sufiksus (123, !) izmēģina pirmos, tāpēc stiprums var
    tikt pārvērtēts.
  - Tikai pirmās 10 zīmes ar leet alternatīvām tiek aizvietotas.
  - Saraksts ir globāls un nesatur latviešu vārdus. Latviešu vārdi var tikt
    novērtēti kā drošāki, nekā tie ir (latviešu valoda ir ārpus projekta tvēruma).
  - Rangi un minējumi attiecas tikai uz ŠO sarakstu un tā kārtību.
  - Minējumu skaits nav uzlaušanas laiks. Laiku aprēķina BRAIN:
    laiks = minējumi / pieņemtais minējumu ātrums.
  - Modulis nelogo un neglabā paroli.
 