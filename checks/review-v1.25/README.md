# Nezavisna provera recenzije M2M 1.25

Prilog uz Recenzija_M2M_v1.25_Teorema_7_Tvrdjenja_9_i_10.docx. Izvorni rukopis i njegov prilog za proveru nisu deo ove arhive. Kontrolni zbirovi sadržaja ovog priloga nalaze se u SHA256SUMS.

## Kako ponoviti proveru

Dovoljan je Python 3.10 ili noviji sa standardnom bibliotekom. Programi ne uvoze kod iz priloga rukopisa niti iz ZTES Minimal. Svaki program prima ime nove izlazne fascikle i, po želji, putanju do korena raspakovanog priloga Admission_Semantics_M2M_Blockchain_v1.25_provera.zip.

    python -I -B audit7.py t7 --paper ../prilog
    python -I -B audit9.py t9 --paper ../prilog
    python -I -B audit10.py t10 --paper ../prilog

Bez opcije --paper programi rade samostalno. Sa njom na kraju porede svoje rezultate sa tabelama priloga. Izlazna fascikla treba da bude nova. Tabele u njoj treba da budu jednake tabelama u fascikli test. Uspeh se prepoznaje po izlaznom statusu 0 i po ispisu zbirnih brojeva.

## Šta proverava koji program

- audit7.py proverava obe konstrukcije Teoreme 7 i linearnu varijantu iz recenzije za svih 629 izbora (a, b, d, E) do b = 6, od toga 283 do b = 5. Za konstrukciju (ii) ispituje 675.452 početna preseka. Neposredno pretražuje 212 malih sistema, 119 originalnih i 93 linearna, sa 51.731 idealom i 192.626 skupova znakova. Računa i cene kada je znak G dostupan. Sa opcijom --paper poredi rezultate sa skupovi/pomocni.csv i skupovi/monotono_G.csv. Izlaz: T7.csv i T7_ideals.csv.
- audit9.py proverava Tvrđenje 9 na svim prirodno označenim porecima do četiri tačke, ukupno 739.073 grupe i 49.374.969 ponderisanih ekvivalenata, i reprodukuje 28.149 slučajeva iz rada. Na lancima do U = 9 proverava pojačanje sa dva najskuplja prva dokaza. Sa opcijom --paper poredi rezultate sa skupovi/neposredni.csv. Izlaz: T9.csv i T9_two_max.csv.
- audit10.py proverava 168 i 136 izvršenja drugog prenosa, klasifikaciju 146 + 44 + 2 za 192 para i opšti kriterijum za n od 1 do 7 položaja, ukupno 145.636 parova. Ne koristi ZTES; raspored je skup znanja primaoca. Izlaz: T10_counts.csv i T10_grid.csv.

## Zapis ponavljanja

final-test.json beleži uspešno ponavljanje svih dvanaest originalnih postupaka iz priloga rukopisa, uz ZTES Minimal v0.1.5 za tri programa koji izvršavaju sisteme. ponavljanje-25-12-2026.txt beleži novo pokretanje tri programa ovog priloga posle raspakivanja: izlazni status, ispis i poređenje šest tabela sa fasciklom test.

Konačne provere isključuju greške u iskazima i konstrukcijama na svim malim slučajevima. Ne zamenjuju dokaze za proizvoljno b. Dodatni rezultati pripadaju recenziji, a ne rukopisu.
