# OEE i ZTES za M2M obračun naknade

U ogledu proveravamo može li primalac pošiljke da otkrije grešku u izveštaju o temperaturi. Svi podaci su sintetički. Koristimo ZTES MemoryStore, bez fizičkih uređaja, mreže, prenosa sredstava ili izmena u izvornom repozitorijumu. Predlog primene Fabrica opisan je u dokumentu i nije deo izvršenog ogleda.

## Sadržaj paketa

- `M2M-ZTES-analiza.docx` sadrži nalaze, izvore i predlog uporednog eksperimenta.
- `probe_m2m.py` pokreće 18 proba sa promenjenim redosledom prijema i osam kontrolnih slučajeva. Dopuna za proveru maksimuma definisana je u funkciji `extended_executor`.
- `results.json` sadrži zbirne rezultate u `counts`, pojedinačne probe u `permutations` i kontrole u `additional_cases`. Polje `invocation_log` prati odabrane pozive, uključujući odbijanja i čekanja.
- `records.json.gz` sadrži prihvaćene događaje i specifikacije za svih 26 proba. Ključ svake istorije je `record_id` iz rezultata. Odbijeni predlozi i pozivi bez predloga ne ulaze u tu istoriju.

## Kako ponoviti ogled

Provereno u Pythonu 3.12. Koristiti pouzdanu lokalnu kopiju [ZTES Minimal, revizija bc3c7a92](https://github.com/ztes-team/ztes-minimal/tree/bc3c7a92cf46315dbb220aa35871d68843e842f5). Kopija repozitorijuma nije u paketu. U raspakovanoj fascikli postaviti je pod imenom `ztes-minimal`, ili prilagoditi putanje. Skripta navodi referentnu reviziju, ali sama ne proverava verziju kopije. Za Git kopiju proveriti da `git -C ./ztes-minimal rev-parse HEAD` vraća `bc3c7a92cf46315dbb220aa35871d68843e842f5` i da korišćeni izvori nisu menjani.

U novom PowerShell prozoru otvoriti raspakovanu fasciklu. Pokrenuti sledeću komandu sa novim imenima izlaznih datoteka.

```powershell
python -I -B ./probe_m2m.py ./ztes-minimal new-records.json.gz | Out-File -Encoding utf8 -FilePath new-results.json
```

Za nezavisnu proveru priloženih istorija izvornim alatom i pokretanje 15 testova primera, iz iste fascikle izvršiti sledeće komande. Provera koristi specifikacije iz istorija. Proveravati samo zapise iz pouzdanog izvora.

```powershell
Set-Location -LiteralPath ./ztes-minimal
$env:PYTHONPATH = (Get-Location).Path
python -B examples/computability/structural-memoization/experiment.py --verify ../records.json.gz
python -B -m unittest discover -s examples/computability/structural-memoization -v
```

Za proveru ponovljenog ogleda zameniti `../records.json.gz` sa `../new-records.json.gz`. Očekuje se 26 poruka „full replay OK“. Porediti sadržaj JSON zapisa, bez obzira na način kompresije.

## Kako čitati rezultate

Za predmet B uzorci 1, 2 i 3 iznose 6, 12 i 7 °C. Proba menja samo redosled njihovog prijema. Uz važeću garanciju, odgovarajuću kalibraciju i nalaz službe kvaliteta, vrednost iznad 8 °C omogućava odobrenje 65 obračunskih jedinica. Prag i iznosi služe samo za ovaj primer.

| Način unosa | Odobreno | Čeka dijagnozu | Provera R2 uspešna |
| --- | --- | --- | --- |
| `direct` | 2/6 | 4/6 | 6/6 |
| `gateway_only` | 6/6 | 0/6 | 6/6 |
| `checked_window` | 6/6 | 0/6 | 6/6 |

Prva varijanta namerno šalje više merenja na mesto predviđeno za jedan dokaz. Druga šalje samo tačan maksimum. Treća čuva tri uzorka sa različitim rednim brojevima i zasebno proverava maksimum. U četiri probe iz prvog reda sistem nije ni stigao do odluke o naknadi.

**Ključna kontrola.** Uporediti `gateway_only_123` i `nominal_wrong_unchecked`. U drugoj probi merenja su 6, 7 i 7 °C. Posrednik u obe prijavljuje 12 °C, a zaseban nalaz službe kvaliteta namerno ostaje isti. Obe istorije prihvaćenih događaja potpuno su jednake. U `nominal_wrong_checked` proverom izvornih uzoraka odbijena je prijava 12 °C i nema knjiženja. U `excluded` predlog obračuna postoji, ali ga uslovi garancije isključuju.

**Granice.** Dopuna pokriva jednu pošiljku, jedan uređaj, jedan interval i tri unapred poznata redna broja. R2 proverava odluku prema dostupnim podacima i pravilima. Za primenu još treba proveriti autentičnost merenja, zatvaranje intervala, rad pod konkurentnim zahtevima i potvrdu mreže. Iz ovih proba se ne može proceniti pouzdanost fizičkog uređaja ili brzina rada blokčejna.
