# Provera rezultata rukopisa v1.25

Dodatak uz rad *Deterministic Admission and Minimal Evidence of Event Order for M2M Payments on Blockchains with Evolving Rules*. Ulazi su sintetički. Od dvanaest programa devet koristi samo standardnu biblioteku. Za preostala tri potreban je i poseban primerak ZTES Minimal v0.1.5. Pogledajte uputstva za B.9 i B.10. Priložene tabele možete čitati bez instaliranja programa.

## Kako ponoviti proveru

Raspakovati arhivu u novu fasciklu i u njoj pokrenuti Python 3.10 ili noviji. Opcije -I i -B izoluju okruženje i sprečavaju zapis keširanih modula. Uključene su provere iskaza programa, pa se režim -O ne koristi.

    python -I -B verify.py --summary

Prva naredba proverava iskaze nad modelom plaćanja, zatim prikazuje zbirne rezultate. Nezavisni postupak poredi rezultate sa priloženim JSON dokumentom.

    python -I -B audit.py results.json

Ispis druge naredbe odgovara audit-results.json. Bez imena datoteke program audit.py obavlja zaseban proračun bez poređenja sa izlazom prvog programa. Za potpun ispis prvog programa može se koristiti naredba

    python -I -B verify.py > ponovljeno.json

Na sistemu Windows ista komanda se može pokrenuti pomoću py umesto python. Za poređenje treba čitati sadržaj JSON objekata. Kodiranje izlaza i prelomi redova zavise od komandnog okruženja.

## Kriterijum susedne zamene i obnova saglasnosti

    python -I -B criteria.py results.json

Naredba pokreće testove iz §§4.2, 4.7.3, 4.7.7–4.7.8 i B.4. Izlaz se po sadržaju poklapa sa criteria-results.json. Program radi i bez ulazne datoteke. Tada sam numeriše poretke i izostavlja poređenje sa ranijim proračunom. Za ponovno stvaranje tri CSV tabele sa istim oznakama poredaka zadati putanju results.json i naziv nove fascikle.

    python -I -B criteria.py results.json --csv ponovljene_tabele

Program stvara novu fasciklu i prekida rad ako ona već postoji, kako bi sačuvao postojeće podatke.

## Neposredni izvori, proizvoljne dopune i obnova uz promenu pravila

    python -I -B evidence.py --compare .

Naredba ponavlja provere iz §§4.2.2–4.2.6, 4.3.6, 4.7.8–4.7.9, A.4 i B.5. Ispis odgovara sadržaju evidence-results.json. Opcija --compare . traži u trenutnoj fascikli tabele ciljevi.csv, zamene.csv i obnova.csv. Poredi oznake i cene za 997 slučajeva, ishode testova i jednakost minimuma za 2.840 parova, te obe cene, ishod i dovoljnost za B i Q u 80 pojedinačnih izbora. Program radi i bez ulaznih datoteka ako se ova opcija izostavi. Za izvoz sve tri tabele novog ogleda upotrebiti naziv nove fascikle.

    python -I -B evidence.py --compare . --csv ponovljena_provera

Za nezavisno poređenje sa criteria.py može se zadati --compare ponovljene_tabele ako je taj izlaz već napravljen. Ispis o uspešnom poređenju šalje se na tok za dijagnostiku. Na standardni izlaz upisuje se JSON. Program ne prepisuje postojeće tabele.

## Tri dopunska rezultata i ogled sa obnovom

    python -I -B extensions.py --compare .

Program prvo računa rezultate iz B.6, potom ih poredi sa politike.csv i dokazi_011.csv. Ne koristi dodatne biblioteke. Bez opcije --compare izvršava sve proračune i izostavlja samo spoljašnje poređenje. Rezultat na standardnom izlazu treba da bude jednak sadržaju extensions-results.json. Dodatnim parametrom --csv može se ponoviti tabela dopune.csv. Ime izlazne datoteke treba da bude novo.

    python -I -B extensions.py --compare . --csv provera_dopuna.csv

Ako su prethodno izvezene tabele iz evidence.py, za proveru iz njih može se navesti --compare ponovljena_provera. U programu su zadržane engleske oznake rezultata. Sledeći pregled povezuje ih sa iskazima i primerima u rukopisu.

* Posledica 2 u §4.2.4. Polje monotone obrađuje četiri neopadajuće trojke iz §4.7.8. Oznaka m označava broj mogućih dužina pri d2, uključujući m = 0 kada d2 nije ostvariva. Rezultati su 400/400, 484/484, 98/392 i 0/144 za m od 0 do 3. Polje monotonicity obuhvata i međusobno neuporedive pojave. Za tri pojave, jednu fiksnu aktivaciju, svaki poredak sa D i svaki skup zahtevanih pojava upoređuje se 4.743 neopadajućih ocena sa testom promenljivih položaja za sve izvore i za neposredne izvore. U 2.479 primera svi dokazi se poklapaju. U preostalim primerima i test i prebrojavanje daju negativan odgovor.
* Lema 4 u §4.3.5. U local_and_cost tri bita označavaju razlike u položajima tri pojave pre projekcije na Z. Stvarni presek predstavlja nulta razlika. Za svaku od sedam drugih razlika postoje četiri mogućnosti. Oznaka 0 isključuje dopunu. Oznaka 1 čuva B. Oznaka 2 menja samo B, a 3 menja i B i uži odgovor. Kada postoji više istorija po preseku, sve daju isti odgovor. Za cenu je važno samo da li se razlikuju od stvarne. Svih osam izbora Z daje 131.072 primera. Test (3) se poredi sa jednakošću porodica za sve S. Kad test ne važi, neposredno se proverava i svedok iz dokaza. Od 75.645 jednakosti u 54.901 su obe porodice prazne (both_empty). U 20.744 primera postoje dovoljni skupovi (same_and_attainable).
* Tvrđenja 5 i 6 u §§4.3.6–4.3.7. Polje local_and_cost koristi isti prostor primera za uži odgovor određen osnovom. Ova kontrola proverava matematičke implikacije za dve oznake, bez pretpostavke da svako označavanje nastaje iz konkretnog ugovora. Nema konačnog minimuma za B u 83.840 primera. Za preostalih 47.232 provereno je ukupno 56.952 najkraćih dokaza Q. U svakom slučaju dodatna poređenja pretražuju se i direktno, nezavisno od formule (4). Proverava se i uslov za r(S) = δ. U 4.434 primera cena zavisi od izbora najkraćeg dokaza (different_supplements). U 72 primera ni najbolji od tih izbora ne dostiže δ (best_more_than_delta). Polje strict_inside broji slučajeve sa 0 < δ < d.
* Polje auxiliary_example ispituje svih 34 ideala poretka na x, y, u, v, z, a, b. Odluka D je neuporediva sa svima, stvarni presek je pun. Svih 128 izbora je isprobano za Q, za B i za B uz poznato Q. Jedini najkraći dokaz za Q je z, a za B par ab. Uz z su potrebna još dva poređenja. Polje short_d navodi sve najkraće dopune same vrednosti Q. Slova ovde znače poređenja pre D.
* Polja nested i weak_direct koriste fiksnu aktivaciju i tri obavezne pojave bez dodatnih izvora. Za H2 se ispituje svih 8.880 izbora poretka, stvarnog preseka i ocene. Uvek postoji optimalan izbor koji se dopunjava za δ. U 744 slučaja postoji i nepovoljan najkraći izbor. U weak_direct prolaze se i sve neprazne potporodice za svaki poredak. Granične pojave se prepoznaju po mogućnosti da samo one promene stranu u punoj porodici preseka. Za svaku od njih traži se ista promena u suženoj porodici. Među 4.440 izbora poretka, potporodice i stvarnog preseka, 1.168 ispunjava H2′(R), uključujući 642 sa stvarnim suženjem. U njima su za sve Bulove ocene ispitani i izbor najkraćeg dokaza u granici i formula za cenu dopune. To daje 24.472 provere, od kojih 15.592 u strogo suženim porodicama.

Brojevi iz različitih polja potiču iz različitih ili delimično preklopljenih matematičkih ogleda. Ne sabiraju se i ne procenjuju učestalost događaja u stvarnim plaćanjima.

## Teorema 4 i nezavisna provera rezultata iz Dodatka B.7

    python -I -B bounds.py --compare .

Proračun se izvršava nezavisno od prethodnih pet programa. Opcija --compare . tek na kraju učitava dopune.csv, extensions-results.json i bounds-results.json za poređenje. Bez te opcije program radi i u praznoj fascikli sa samo bounds.py. Standardni izlaz u oba slučaja sadrži JSON.

* Oznaka table13 obuhvata 355 poredaka, 997 parova (P, J) i svih 170 parova sa d = 1. Kod 60 parova iz 52 poretka izbor najkraćeg dokaza menja cenu dopune. U 44 poretka to se dešava na jednom preseku, u osam na oba.
* Oznaka posledica2 odnosi se na promenu aktivacije G i 16 parova deklaracija. Na 17.292 funkcije ocene ispitana je jednakost porodica dokaza za pune i neposredne izvore. Među 12.700 neopadajućih ocena svi iskazi Posledice 2 važe u 7.480 slučajeva, a u svim ostalim nijedan. Oznaka proper_H2prime proverava posebni slučaj Leme 4 za neposredne izvore i Tvrđenje 6(b) za 250.928 izbora koji uključuju i funkciju ocene.
* Oznaka lema4_tvr6 koristi lokalne razlike za tri znaka i sve izbore Z, kao u B.6. Za 46.208 konfiguracija sa 0 < b < ∞ proverene su granice iz (5). attains_arbitrary_bound broji primere sa najvećim ukupnim troškom 2b, attains_best_bound sa najmanjim ukupnim troškom 2b − 1, a attains_unique_bound one među potonjim primerima u kojima je prvi dokaz jedinstven. Ova tri broja su 3.000, 20.936 i 16.816. Reč je o apstraktnim oznakama u odnosu na stvarni presek. Dostižnost na parcijalnim porecima proverava se zasebno.
* Oznaka chains odnosi se na b nezavisnih lanaca dužine dva za b od 1 do 5. Polje r_hist prikazuje koliko najkraćih dokaza Q zahteva dopunu date veličine. Polje unique_b1 daje slučaj jednog znaka. Oznaka path_family obuhvata konstrukciju (6) za k od 1 do 3. Kod svakog podskupa znakova program računa da li neki njegov nadskup predstavlja ostvarivi presek sa pogrešnim odgovorom. Zato se ispituju svi skupovi znakova bez pretpostavke da je neki od njih optimalan. Uz 34, 402 i 4.756 preseka, jedinstveni najkraći prvi dokazi zahtevaju 1, 2 i 3 poređenja, a dopune još 2, 3 i 4. Oznaka original_example označava drugačiju ocenu za isti poredak sa sedam pojava iz §4.3.7.
* Oznaka examples proverava primere bez H2, bez H2′(R) i sa dva jednako kratka prva dokaza. Oznake 1, 2 i 4 su bitovi za x, y i z. Broj koji predstavlja skup dobija se sabiranjem bitova njegovih članova.

Ukupan trošak broji različita potvrđena poređenja sa D. Ne obuhvata izbor dokaza, izvršavanje programa, mrežne poruke ili trošak upisa. Konačne provere služe za kontrolu konstrukcija. Dokaz za proizvoljno b nalazi se u §4.3.8.

## Datoteke

* bounds.py proverava oštre granice (5), konstrukciju (6) i rezultate iz B.7. bounds-results.json sadrži sve zbirne rezultate te provere.

* extensions.py proverava Posledicu 2, Lemu 4 i Tvrđenje 6 uz kontrolu Tvrđenja 5. Rezultati su u extensions-results.json, a pojedinačni troškovi ogleda iz §4.7.9 u dopune.csv.

* verify.py generiše redoslede, računa ishode i proverava formule prebrojavanjem.
* results.json sadrži zbirne rezultate (summary), 355 poredaka (cases) sa svim presecima i poseban ogled sa X i Y (markers). Polje admission_families čuva oba testa Leme 3 za 475 prihvaćenih parova. Polje summary.time opisuje ogled sa rokom.
* preseci.csv sadrži 997 redova, po jedan za svaki par poretka i ostvarenog preseka u osnovnom modelu. Redni brojevi poredaka počinju od 1, istim redom kao u cases.
* svedoci.csv izdvaja 15 poredaka sa sigurnim prihvatanjem i različitim verzijama. Za svaki par redosleda samo D i G menjaju mesta.
* kontrolni_tok.csv sadrži devet preseka ogleda sa dodatnim pojavama X i Y.

* lema3.csv sadrži 475 redova sa prvobitnim poretkom P i njegovim dopunjenjem P⁺, pretpostavkom H2, uslovom H2′, cenom pokrivanja i stvarnim minimumom. Ako H2′ ne važi, naveden je dovoljan skup koji promašuje neku tačku granice. Znak ∅ je prazan skup. Crta u polju za protivprimer znači da takav izbor ne postoji.
* vreme.csv prikazuje 24 slučaja, svaki za svih 16 podskupova četiri izvora, u ukupno 384 reda. U koloni odgovori_par razlikuju se međusobno moguće ocene pri jednakom paru vremena i objavljenim poređenjima.
* audit.py ponavlja osnovne rezultate i proverava Teoremu 3 za sve poretke na pet označenih elemenata i Lemu 3 za sve poretke na četiri elementa. audit-results.json sadrži zbirne rezultate, konkretne svedoke i poređenja.

* criteria.py ispituje da li se za dva cilja poklapaju svi dovoljni skupovi potvrda. Posebno računa minimume. Rezultate sumira criteria-results.json.
* ciljevi.csv spaja oznake poredaka iz preseci.csv sa četiri cene, brojem dovoljnih skupova za B i proverom da li su svi dovoljni skupovi za B i Q jednaki. Kod prihvaćenih pokušaja poslednja kolona daje cenu osnova posle nezavisne potvrde prihvatanja.
* zamene.csv sadrži po osam zapisa za svaki od 355 poredaka. U polju F_d2 su tri ocene pri d2 za prefikse dužina 0, 1 i 2, napisane sa zarezima kako bi se sačuvale vodeće nule. Vrednost 1 u polju uslov_zamene znači da svaka razmatrana zamena koja menja B menja i Q. Kolone isti_dovoljni, paritet i isti_minimumi su tri odvojena proračuna. Poslednje četiri kolone sadrže po jedan protivprimer kada uslov ne važi. Položaji članova S prema D određeni su redom red1.
* obnova.csv sadrži svaki stvarni red i svaki skup potvrda iz četiri varijante ogleda. Kolone dovoljno_Q i dovoljno_B utvrđuju da li dati izbor određuje svoj cilj. Kolone granica, pokriveno i H2_lokalno odnose se na osnov B i Z = V. H2_lokalno je uslov H2′(V) iz Leme 3.

* evidence.py nezavisno gradi poretke presecima potpunih redova i grupiše preseke prema otkrivenim poređenjima. Posebno ispituje kriterijume na grafovima za pune i za projektovane preseke.
* evidence-results.json sadrži rezultate svih provera iz B.5. Polje ledger sadrži zbir za prvobitni primer sa opozivom. Polja switching, filtered i three_fixed proveravaju tvrdnje o izboru izvora i grafovima. U poljima mixed i full_row_check nalaze se rezultati za obnovu pri promeni pravila. Mali granični primeri su u renewal i limits.
* politike.csv sadrži 2.840 parova poretka i pravila. Za isti ključ poznate_veze i F_d2 iz zamene.csv dodata je kolona broj_dostiznih_duzina za broj m iz §4.7.8.
* obnova_011.csv obuhvata svih 997 parova poretka i preseka uz obnavljanje dozvole. Kolona p ima vrednost 0, 1 ili 2 za d1, d2 ili d3. Kolona g_nepoznato je 1 ako su pre otkrivanja odgovora ili poređenja moguće različite aktivacije. Poslednje dve kolone daju δ i d iz Tvrđenja 5.
* dokazi_011.csv izdvaja svih 170 parova sa d = 1. Polja najkraci_Q i najkraci_B navode sve optimalne skupove znakova za oba cilja. Razmak spaja znakove koji se dokazuju zajedno. Kosa crta razdvaja različite optimalne izbore. Prazan dokaz označen je sa ∅. Poslednje dve kolone ispituju da li bar jedan, odnosno svaki najkraći dokaz Q sadrži položaj C prema D.

CSV tabele koriste UTF-8, sa zarezom kao razdvajačem polja.

## Čitanje podataka

G uvodi d2, H uvodi d3, A daje saglasnost, B je opoziva. D označava pokušaj. U kontrolnom toku X sledi posle G i A, a Y prethodi H i B, pri čemu X prethodi Y. Poznata veza GD znači da je G pre D. Redosled AGDHB čita se sleva nadesno. Presek AG je skup, sa oznakama po abecedi. Presek i skup potvrda mogu biti prazni. Za svaku pojavu izabranog skupa proverava se strana odluke na kojoj se nalazi u izvornom preseku.

U results.json polje basis ima verziju pravila i podatak o prefiksu saglasnosti. Oznake initial, A i B odgovaraju dužinama 0, 1 i 2. Vrednost null za saglasnost znači da važeće pravilo ne zahteva taj tok. U ovom modelu svaka verzija aktivira se samo jednom.

Kolona minimum_F odgovara pitanju da li nalog prolazi. Kolona minimum_B traži tačnu aktivaciju i prefikse koje ona zahteva. Oba minimuma dopuštaju sve izvore. Skup direktne_potvrde predstavlja jedinstven najmanji izbor unutar potrebnih tokova. U koloni minimum_B_uz_prihvatanje prethodno su isključena sva odbijanja. Prazno polje u toj koloni znači da posmatrani pokušaj nije prihvaćen. Uslovni minimum iz §4.7.4 izračunat je prebrojavanjem. Za njega se ne pretpostavlja H2 posle filtriranja.

## Ograničenja porodice istorija i vremenske oznake

U polju admission_families oznaka given odnosi se na početni P, a common na sve zajedničke parne odnose P⁺ preživelih redova sa pozitivnom ocenom. Skup tih odnosa je common_order. Broje se izvorni parovi (P,J) i onda kada se P⁺ poklapa za više ulaza. Svakoj graničnoj pojavi potrebno je bar jedno ostvarivo odstupanje iz formule (2). Polje miss navodi granične pojave kojima nedostaje svedok. Polje exact kaže da li su svi izbori ispravno klasifikovani, equal_price da li je najmanji broj potvrda isti u oba proračuna. Polje counter sadrži jedan dovoljan izbor koji ne pokriva obe granice, ako postoji. Parametar true_min meri stvarni minimum po (1), a covered_min minimum po pokrivanju.

Vremenski ogled je zaseban model sa celobrojnim vremenom. Za ovlašćenje koje važi zaključno sa t = 100 upoređuju se prikazi tačnog vremena, parova, svih vrednosti zajedno i samo istinitosne vrednosti t ≤ 100. U svakoj od četiri dopuštene permutacije G i A su pre D, H i B posle D. Ovih šest mogućih vremena nije dodeljeno postojećem javnom sistemu. U ispisu se 1 odnosi na prihvatanje i 0 na odbijanje.

U programu audit.py četiri bita predstavljaju pripadnost skupu, a svaki bit šesnaestobitnog broja po jedan izbor S. Izbor S se uklanja ako postoji dopuna koja se slaže sa stvarnim presekom na S, a daje drugačiji odgovor. To se upoređuje sa dvema porodicama pokrivanja. Interna oznaka 99 označava nedostižnu cenu. U tematskim primerima vrednost -1 u osnovu označava da saglasnost nije zahtevana. Polje local proverava samo prazan poredak i preklapa se sa filtered, koje obuhvata svih 219 poredaka na četiri elementa. Rezultati se ne sabiraju.

## Kako čitati nove oglede

U osnovnom modelu g označava aktivaciju, F ishod, Q uređeni par (g, F), a B aktivaciju i prefikse koje ona zahteva. Sva poređenja za isti par (P, J) koriste iste izvore. Pri računanju c_Q oba odgovora moraju se dobiti iz jednog skupa potvrda. Izdvojena vrednost Q unapred se ne otkriva. U tabelama oznaka 1 znači da uslov važi, a 0 da ne važi. Prazan skup u listama optimalnih izbora unutar JSON datoteka predstavlja prazan niz znakova.

U ogledu sa obnovom aktivacija d2 je fiksna. Registar čuva potpisane akte za isti nalog. Pojava a daje saglasnost, c je obnavlja ili daje ponovo. Oznake b i e predstavljaju opozive u različitim varijantama.

* obnova ima dva reda, aDc i acD. Poznati su a < c i a < D. Ishod je uvek pozitivan. Poređenje c sa D jedino određuje koja saglasnost važi.
* opoziv ima tri reda, aDbc, abDc i abcD. Poznati su a < b < c i a < D. Samo u srednjem redu nalog se odbija.
* potvrda dodaje nezavisnu potvrdu ispravnog prijema. Ostaju prvi i poslednji red prethodne varijante. Za B dovoljno je ili b ili c. Svaki izbor sa samo jednom od tih pojava ima cenu jedan. Pokrivanje granica prepoznaje samo jedan od ta dva najkraća dokaza, zavisno od stvarnog preseka.
* jednake_cene dopušta sva četiri položaja D u odnosu na a < c < e. Cene za Q i B su redom 1, 2, 2 i 1, dok izbor {a, e} za unutrašnja dva položaja određuje samo Q.

## Kako ponoviti Tabelu 13

U ogledu 011 oznaka C zauzima mesto ranije oznake za opoziv. A je prvo izdavanje, C neprekinuta obnova, G i H dve su promene pravila. AC u poznatim vezama znači da je A pre C. AG u koloni presek označava skup {A,G}. Prazan presek ostaje prazno polje. Pri upoređivanju sa prvobitnim podacima koristiti mapiranje oznake B u C u vezama i preseku. Redovi nisu identifikovani fizičkim rednim brojem u datoteci.

U obnova_011.csv izdvojiti ostatak_posle_poznatog_Q = 1. Taj podskup ima iste ključeve (poznate_veze, presek) kao dokazi_011.csv. Za presek AG važi akt A, a za ACG akt C. Kombinacije poslednja dva pokazatelja u dokazi_011.csv imaju sledeće značenje.

* 0, 0 — nijedan najkraći dokaz Q ne određuje i B. Za A ima 68, a za C 36 slučajeva.
* 1, 0 — neki najkraći dokazi Q otkrivaju B, a drugi ga ostavljaju otvorenim. Za A ima 17, a za C 43 slučaja.
* 1, 1 — svaki najkraći dokaz Q određuje B. Za A nema takvih slučajeva, a za C ih ima šest.

Za poredak AC GH i presek ACG, najkraći dokaz AD GD DH izdvaja Q i ostavlja oba položaja C. Jednako kratak dokaz CD GD DH utvrđuje i B. U oba slučaja broj poređenja za Q je tri. Kad je Q poznat bez dostavljenih znakova, potreban je još jedan znak za C. Za isti poredak i presek AG minimumi su tri i četiri.

U dopune.csv su navedeni isti ključevi P i J kao u kolonama poznate_veze i presek. Qmin i Bmin navode sve najkraće dokaze. Kosa crta razdvaja skupove poređenja, a ∅ označava prazan skup. Oznaka AD znači A < D, a DA znači D < A. Redosled zapisa poređenja unutar skupa nije važan. Kolona Q_costs dodaje svakom najkraćem dokazu Q njegov r(S) iza znaka jednakosti. Najniža i najviša cena su r_min i r_max. Oznake none, some i all u koloni category odnose se redom na slučajeve u kojima nijedan, samo neki ili svi najkraći dokazi Q već određuju B. To su tri kolone cena Tabele 13, ukupno 104, 60 i 6 slučajeva. Za P = AC GH i J = ACG, dokaz AD DH GD košta još jedno poređenje, a CD DH GD ne traži nijedno. U oba slučaja d = 1 i δ = 0.

## Kontrolni rezultati

* Od 355 poredaka, 74 daju prihvatanje u svakoj dopuni, 81 odbijanje u svakoj, a 200 zavisi od redosleda. U 15 od prva 74 verzija je neodređena.
* Za 997 parova provereno je 15.952 izbora potvrda. Za 226 parova minimum za B strogo je veći nego za F. Od 475 prihvaćenih parova, u 201 je nezavisna potvrda ispravnog prihvatanja smanjila minimum za B.
* U ogledu sa X i Y postoji 28 redosleda, devet preseka i 576 izbora potvrda. Za presek AGX neposredno su potrebni A, B, G i H. Dovoljno je potvrditi X pre D i Y posle D ako su dopušteni posredni dokazi.

* Početni P ima 123 slučaja sa H2 i još 82 sa H2′. U 69 daljih slučajeva očuvan je samo broj, a u 201 cena je precenjena. Za P⁺ četiri kategorije imaju redom 308, 45, 81 i 41 slučaj.
* Prikaz vremena po parovima ostavlja oba ishoda moguća u 128 od 384 kombinacije. Uvek je reč o paru {100, 101}.
* Na 4.231 poretku pet označenih elemenata ispitano je po 3.486.208 izbora S i Z. U 284.160 provera nad porodicama preseka lokalni uslov uvek se slaže sa neposrednom proverom ekvivalencije za sve izbore.

* Za B je u 231 od 997 slučajeva potrebno više poređenja nego za g. Za svih 15.952 izbora dovoljnost za Q poklapa se sa dovoljnošću za B pri nizu ocena 010. Za sve prihvaćene parove uz nezavisnu potvrdu ispravnog prijema poklapaju se dokazi za g i B.
* Za osam mogućih nizova ocena ispitano je 127.616 izbora. Od 2.840 parova poretka i pravila, 2.232 ispunjavaju kriterijum, u 50 se poklapaju samo minimalne cene za svaki presek, a u 558 cene se razlikuju bar na jednom preseku. Testovi susednih zamena, pariteta i svih dovoljnih skupova slažu se na svakom paru.
* Uz fiksnu aktivaciju i tri pojave osim D ispitano je 2.048 parova poretka i Bulove funkcije na ostvarivim presecima. U 438 slučajeva svi dovoljni skupovi se poklapaju, a u još 12 samo minimumi. Za obnovu saglasnosti četiri varijante obuhvataju 8, 24, 16 i 32 izbora.

* Za 16 parova deklaracija i 219 poredaka u switching ispitano je 18.000 podela po Y i 17.292 funkcije F. Za Tvrđenje 1 obe strane ekvivalencije su tačne u 5.375 slučajeva, za Tvrđenja 2 i 3 u 9.792. U svim drugim slučajevima obe odgovarajuće strane su netačne.
* Za 255 porodica preseka sa promenljivim deklaracijama u filtered ispitano je 59.990 podela po Y i 44.084 Bulove funkcije. U three_fixed, pri stalnoj aktivaciji i tri podatkovne pojave, za 209 porodica postoje po dve prihvatljive funkcije, za 46 nijedna. Polja filtered u audit-results.json i u evidence-results.json pripadaju različitim ogledima.
* Pravilo 011 daje 85 poredaka sa dva moguća akta za isti pozitivni odgovor pri d2. Od 170 odgovarajućih slučajeva u 132 je pre otkrivanja odgovora nepoznata i aktivacija. U 104 je δ = 1, a u 66 je δ = 0. U preostalih 827 parova iz ogleda d i δ su jednaki nuli.

Prebrojavanje je kontrola modela i konkretnih dokaza. Zaključak za proizvoljan konačan poredak zasniva se na matematičkom dokazu u rukopisu. Brojevi ne mere protok, cenu transakcije ili pouzdanost mreže.


## Tvrđenje 7 i Teoreme 4–6, §§4.3.8–4.3.11 i B.8

    python -I -B sharpness.py --compare .
    python -I -B sharpness.py --compare . --export ponovljeno

Druga naredba ujedno snima tri CSV tabele u novu fasciklu. Za Tabelu 18 u trojke.csv izdvojite b = 4 i parove (a,d) redom (2,2), (2,3), (2,4) i (4,4). Broj preseka je u ideals, broj najkraćih dokaza para u nQ, a raspon troška u K_min i K_max. Za Tabelu 15 sabiranje kolone orders u payment_6.csv daje 168 izvršenja. Program izračunava sve rezultate pre otvaranja priloga. Nezavisno proverava preklapajuće zbirne nalaze iz bounds-results.json, konstrukcije i svih 170 redova dopune.csv. Poredi i svoje rezultate sa priloženim tabelama i sa sharpness-results.json. Na standardni izlaz šalje JSON. Status provere se ispisuje odvojeno.

- sharpness-results.json sadrži podatke local, renewal, cases i triples. Brojanja po b su u local.by_b. miss_b je broj slučajeva u kojima ni najbolji izbor ne dostiže b. unique znači da postoji tačno jedan najkraći dokaz Q.
- konstrukcije.csv pokriva nezavisne lance (chains), b = 1 (unique_b1), konstrukciju (6) (eq6) i izmene iz Tvrđenja 7 (changed). Za svaki indeks j naveden u change dodaje se u_j < z_(j−1). Crtica u koloni change znači da nema dodatnih veza.
- trojke.csv proverava zasebne konstrukcije iz B.8 uz Teoremu 5 za sve dopustive trojke sa 1 ≤ b ≤ 5. Ovo su pojedinačne konstrukcije koje dostižu granice. Univerzalne gornje ocene dokazane su u tekstu.
- U obe tabele n broji događaje bez D, ideals ostvarive preseke, a i b minimalne dužine dokaza Q i B. d meri cenu uz već poznatu vrednost Q. delta je b − a. nQ i nB broje najkraće dokaze. S i T prikazuju jedini najkraći dokaz odgovarajućeg cilja, zvezdica znači više rešenja. r i K su cena dopune i zbirna cena. histogram uparuje svaku vrednost r sa brojem najkraćih dokaza Q koji je ostvaruju.
- dopune.csv sadrži svih 170 parova poretka P i preseka J sa d = 1. AB označava A < B. Qmin i Bmin daju najkraće dokaze, a Q_costs prikazuje cenu dopune svakog prvog dokaza. Kod category, all znači da svaki najkraći dokaz Q već dokazuje B, some da to važi za neke, none da je svakom potrebna jedna dopuna.
- prihvaceni.csv proverava dodatne oštre granice za već poznato prihvatanje iz Teoreme 6. Redovi arbitrary i best koriste različite konstrukcije. Kod obe je a = m, a broj ostvarenih pozitivnih preseka je admitted_cuts. Obuhvaćeno je 1 ≤ b ≤ 8.
- Lokalnih 131.072 slučaja na tri znaka obuhvata sve četiri lokalne oznake za svaku nepraznu razliku i osam izbora izvora. Ne predstavljaju uzorak transakcija. Program za konstrukcije zasebno računa zatvorene preseke i pretražuje dokaze. Za (6) i njegove izmene do k = 3 proverava i direktnim nabrajanjem podskupova. Matematički dokazi imaju širi obuhvat od proračuna.

## Zajednička ostvarivost krajnjih cena i dostupnost znaka G

Iz iste fascikle pokrenite sledeću proveru. Koristi samo standardnu biblioteku jezika Python 3.10 ili novijeg.

    python -I -B joint_prices.py --compare nove_provere

Opcija --export uz ime zasebne nove fascikle omogućava da sačuvate ponovljene rezultate. Poređenje čita postojeće podatke tek posle računanja. U ovoj proveri isti kod za pretraživanje podskupova služi i za kontrolu rasporeda u ztes_order.py. Program sharpness.py primenjuje odvojen postupak za zasebne porodice iz B.8.

### Teorema 5, §4.3.10 i Tabela 19

- nove_provere/parovi_granica.csv ima po jedan red za svaku dopuštenu celobrojnu petorku (a,b,d,L,U) do b = 5. Za b od 0 do 5 ima redom 1, 4, 11, 25, 50 i 91 slučaj. Ukupno je 182 petorke za 56 trojki, uključujući nultu. To su sve predviđene vrednosti parametara u ovom opsegu. Svaki red prikazuje jednu realizaciju na poretku.
- Svaki mogući presek prema D mora biti zatvoren naniže. Program generiše takve preseke, utvrđuje koji čuvaju svaki od ciljeva, zatim ispituje skupove poređenja po rastućoj veličini. Svaki put direktno računa dopunu i proverava raspodelu cena.
- U funkciji joint oznaka w odgovara tipu 1. Tip 2 koristi par (c,e) umesto (x,y). Tip 3 koristi trojku (h,i,j) umesto (x,y,z). Oznaka f znači tip 4, a x, y, u, z i a dolaze iz (6). Izabrani znaci u ovom primeru imaju smer pre D.
- Za Tabelu 19 izdvojite a = 3, b = 5 i d = 4, zatim sortirajte po L pa po U. Prikažite L, U, nQ, K_min i K_max. L i U su viškovi iznad b. Kolone K_min i K_max daju krajnje ukupne cene, r_min i r_max cene dopune, a histogram parove cena_dopune:broj_izbora. Za red (L,U) = (0,2) dobijaju se četiri izbora i histogram 2:1 3:2 4:1.
- Ako izaberemo x na tačno j od U − L lanaca, ukupna cena je b + L + j. U tim konstrukcijama može se ostvariti svaka međucena. U proizvoljnom slučaju teorema ograničava krajnje cene.
- Polje n broji pojave bez D, ideals proverene preseke, a nQ i nB sve najkraće dokaze Q i B. S i T su njihove oznake kada je izbor jedinstven. Znak + povezuje članove dokaza, * označava više izbora i - prazan dokaz. Redosled oznaka u skupu je nebitan.

### Tvrđenje 8, §4.3.12

U nove_provere/upravljanje.csv je za svako b od 1 do 6 ista porodica prihvaćenih preseka sa dva izbora izvora. G_allowed = 0 isključuje poređenje G sa D. G_allowed = 1 ga dopušta. U oba režima upravljački tok je potpun. G je pre D, a svi y i x su posle D. Dve strane poređenja se stoga čitaju u tom smeru. Bez G važi a = b, K_min = b i K_max = 2b. Sa G je za b ≥ 2 jedini najkraći prvi dokaz G, pa oba ekstrema iznose b + 1. Za b = 1 vide se tri jednako kratka izbora kad je G dostupan.

## Dva ogleda na ZTES Minimal v0.1.5, §§4.9 i B.9

ZTES Minimal v0.1.5, revizija f322459a95062d5c5587058584c4009d8eedc51f
https://github.com/ztes-team/ztes-minimal/tree/f322459a95062d5c5587058584c4009d8eedc51f

Potreban je zaseban, neizmenjen primerak tog izdanja i Python 3.12 sa NumPy. Pratite uputstvo repozitorijuma za okruženje. Ovde je korišćena memorijska varijanta spremišta. Objavljeni programi se ne menjaju. Pokrenite sledeće naredbe iz direktorijuma u kojem je ztes_m2m.py. Putanju u navodnicima prilagodite mestu lokalnog primerka izdanja.

    python -I -B ztes_m2m.py "../ztes-minimal" --compare ztes_podaci
    python -I -B ztes_m2m.py "../ztes-minimal" --compare ztes_podaci --out kontrola
    python -I -B ztes_m2m.py "../ztes-minimal" --workers --out novi_rasporedi

Svaka izlazna fascikla mora biti nova. Opcija --workers ponavlja i 90 izvršenja sa konkurentnim izvršiocima i tri referentna rasporeda. Brojevi različitih izlaza tada zavise od stvarnog raspoređivanja. --compare proverava samo deterministički deo. U njemu su provereni kontrolni zbirovi sedam objavljenih datoteka, zbirne vrednosti iz tabela inheritance, izvorni kontraprimer H4 tog ogleda i svih 16 pojedinačnih izostavljanja za payment. Cela izvorna serija izostavljanja ponavlja se zasebnom naredbom na kraju ovog dokumenta. Oznake H3 i H4 unutar izvornih programa odnose se na njihove sopstvene hipoteze. U rukopisu tim oznakama obeležavamo pretpostavke modela.

### Rezultati u fascikli ztes_podaci

- kontrola.json čuva precizan identifikator izvora, zajednički predlog, nizove ostalih pojava, relacije poretka payment, nalaze izvornog H4 i slučaj payment.
- payment_168.csv daje svih 168 linearnih proširenja zadatog poretka. R1–R3 su zahtevi, F1–F3 provere, O je posebno odobrenje za zahtev 2, T prvi prenos i D provera drugog prenosa. U polju cut su tačno pojave ispred D. U polju decision vrednost false označava odbijeni predlog. Taj pokušaj beleži spoljni posmatrač. Posmatrač iz lokalnih nizova za primaoca izdvaja proveravanu odluku D i eventualni upis po toj odluci. Primalac unapred ne dobija položaj D, dužinu celog zapisa ni globalne adrese.
- payment_6.csv grupiše redoslede po preseku. Oznaka u Q_evidence ili B_evidence je pozitivan znak ako je u cut, inače negativan. Svaki izvor je dostupan. Broj a je najkraći dokaz para, b najkraći dokaz osnova, d cena uz samu vrednost para, r cena dopune konkretnog dokaza, K zbirna cena. Cena je broj potvrda o položaju prema D. Izbor potvrda ne prenosi dodatni podatak.
- snapshot_10.csv sadrži deset novih, kontrolisanih izvršenja. Potpuni nizovi četiri učesnika i dvanaest sažetih rundi isti su u svih deset izvršenja. D je jedini poziv passage, odmah iza spajanja sa rednim brojem before_D. Oznaka Mi čita se Mi < D kada je i ≤ before_D, a D < Mi inače. position je referentna globalna pozicija u zapisu koju ne otkrivamo primaocu. Najkraći dokazi računaju se samo preko dvanaest oznaka Mi i deset ovde konstruisanih istorija.
- ponovljeni_rasporedi.json prikazuje jedno zasebno izvršavanje postojećeg ogleda iz experiments/passage/run.py, part_a(True). Izvorni rezultati su u experiments/passage/results/ztes.json. Poređenje rezultata ima smisla na nivou uslova i ponašanja, a ne kao zahtev da slučajno raspoređeni nizovi budu identični. Nije ponavljana simulacija vremena čekanja.

### Granice ogleda

U novim slučajevima programski je proverena valjanost celog upisanog zapisa. Za odbijeni pokušaj zasebno je proverena povratna vrednost poziva. Elementi poređenja su lokalno imenovani događaji, a šira istorija se zadržava za kontrolu. Autentičnost selektivnog izvoda je zasebna pretpostavka. Ovi primeri imaju stalnu aktivaciju. Potvrđuju razliku između Q i B i cenu na konkretnim izvodima. Opšte granice su dokazane u rukopisu.

### Kontrole za §§4.9.1–4.9.3 i Tabelu 16

Pokrenite iz raspakovane arhive uz istu putanju do izvornog izdanja.

    python -I -B ztes_order.py "../ztes-minimal" --compare nove_provere

Priloženi podaci u ztes_podaci služe kao osnovna serija za proveru. Poseban primerak ZTES Minimal v0.1.5 ostaje neizmenjen. Opcija --export sa novom fasciklom čuva rezultate. Skripta se oslanja na joint_prices.py za računanje cena. Podaci u nove_provere imaju sledeće značenje.

- payment_orders.csv daje 168 izvršenja. Filtriraju se sve permutacije devet poziva. Kolone order, cut, answer, record_length, events_before, local_projection i replay služe kontroli. U osnovnom izvodu primalac zna lokalne tokove, posmatrani poziv D, kandidata i dopuštene rasporede. Ne dobija stvarni raspored, presek, ocenu, globalne adrese ni broj zapisa. Za odbijeni poziv potrebno je nezavisno svedočanstvo o pokušaju.
- payment_views.csv proverava šest preseka u režimima base (osnovni izvod), length (sa dužinom zapisa), rank (sa brojem okolnih pojava pre D) i both (sa oba podatka). Znaci u skupu cut znače pre D, preostali posle D. Učešće više pojava u dokazu beleži se znakom +.
- payment_guarded_136.csv beleži novih 136 izvršenja na istom primeru plaćanja. Spoljni raspoređivač pre poziva D zahteva da se O već dogodilo ako je R3 evidentirano, a F3 još nije. Ova kontrola koristi tekući prefiks. Primalac mora unapred znati i moći da se osloni na dodatni uslov. Pravilo nije deo kriterijuma prenosa u ZTES Minimal.
- common_pairs.json sadrži svih 23 zajednička odnosa za svaku od dve porodice. payment_conditional.csv daje cene za pet preostalih preseka. Za prvi red Tabele 16 u payment_views.csv izaberite view = base i orders = 30. Za drugi red u payment_conditional.csv izaberite orders = 30. U oba reda nQ = nB = 1. Prikažite a, b, d, S, T, r_min i K_min. U svih ostalih 106 rasporeda K_min = K_max = b.
- snapshot_positions.csv daje 46 položaja poziva uz fiksni niz od 60 okolnih poziva i isti predlog treće runde. U primarnoj seriji (primary = 1) ima deset položaja. rank je broj okolnih poziva pre D, before_D dužina prefiksa spajanja, a position globalni položaj poziva u zapisu. Nijedan od ovih brojeva nije u osnovnom izvodu.
- snapshot_views.csv obuhvata deset položaja u primary i svih 46 u expanded. position_visible = 1 označava kontrolu sa otkrivenim položajem. Pri skrivenom položaju b je jedan na krajevima i dva na ostalim prefiksima. Pri otkrivenom položaju u fiksnom nizu b je nula. Oznaka ideals u ovim tabelama broji razmatrane slučajeve posle ograničenja pogleda. Više položaja može dati isti presek spajanja.

### Potpuna kontrola izvornog ogleda o izostavljanju događaja

Iz korena neizmenjenog izdanja v0.1.5 može se nezavisno proveriti svih 1.612 izostavljanja uz 114 ciljeva na 47 zapisa. Komanda se izvršava zasebno od dvanaest programa u ovom prilogu.

    python -I -B experiments/inheritance/run.py --check

Pri proveri sa zadržanim koordinatama nijedan nepotpuni primer ne prolazi. Pri pojednostavljenoj proveri prolazi pet. To je kontrola izvornog ogleda o nepotpunim tokovima. U §4.9 su okolni tokovi potpuni i menja se vidljivost redosleda.

## Skupovi cena i broj najkraćih prvih dokaza, §§4.3.13–4.3.15 i B.10

    python -I -B cost_sets.py --compare skupovi

Ostavite fasciklu nove_provere pored programa. U njoj su kontrolni podaci iz B.8. Poređenje sa njima sledi posle računanja. Za izdvajanje novih rezultata može se umesto --compare skupovi zadati --write novi_skupovi, sa imenom nove fascikle.

U kolonama a, b i d stoje redom najmanji broj potvrda za aktivaciju i ishod Q, za osnov B i za B uz nezavisno poznat Q. Ako je S najkraći dokaz Q, onda K(S) broji potvrde iz S i njegove najmanje dopune. Kolona E daje ostvarive viškove K(S) − b, a prices ukupne cene. U r_counts par r:n znači da n najkraćih prvih dokaza traži dopunu dužine r.

- neposredni.csv i lanci.csv proveravaju Tvrđenje 9 na ukupno 28.149 konačnih slučajeva i na lancima do U = 8. Prva četiri reda neposredni.csv obuhvataju 7.413 izbora do tri pojave. Za n = 4 obrađen je samo poredak dva nezavisna dvočlana lanca. Među 20.736 izbora za ovaj poredak nalazimo 216 sa U = 2 (U_two), uključujući 108 u kojima je čitav jedan lanac pre D, a drugi posle D (mixed_two). Svaki broj u raspodeli za lance jednak je odgovarajućem binomnom koeficijentu. U praznina.csv prikazana je provera svih 256 maski za primer sa dve vrste i dve kolone. Kolona feasible označava 47 maski koje su mogući preseci. Kolone sign_set_proves_Q i sign_set_proves_B ispituju dovoljnost znakova za svaku masku.
- pomocni.csv i monotono_G.csv obrađuju ista 283 izbora (a,b,d,E) do b = 5 za dva režima Teoreme 7. Uparuju se po prve četiri kolone. U prvom režimu direct_tests broji dodatno ispitane podskupove do veličine a za b ≤ 3. Nula izvan tog opsega znači da se koristio samo postupak preko minimalnih razlika. U drugom režimu before i accepted broje preseke pre i posle potvrde prijema. Kolone sa prefiksom G_ važe kada je poređenje G sa D dostupno.
- brojevi.csv daje Tabelu 20. Zbir kolone sets je 283, od čega 101 skup ima prazninu, a 182 su neprekinuta. Zbir choices je 624 po režimu. Brojevi se odnose na konstrukcije u dokazu, bez prebrojavanja svih sistema koji realizuju iste parametre. Za poređenje iz §4.3.15 pronađite U = 5 u lanci.csv i a = b = d = 5, E = 0 1 2 3 4 5 u pomocni.csv i monotono_G.csv. Kolona nQ u prvom slučaju daje 32, a choices u druga dva daje 6.
- monotono_primer.csv proverava (15) za b od 2 do 8. Za b = 4 pročitajte K_min i G_K_min. Bez poređenja G cena je sedam, a sa tim poređenjem pet. U oba režima b ostaje četiri.
- petorke.csv sadrži 336 slučajeva Teoreme 5 do b = 6. jedan_znak.csv sadrži 16 kontrola Tvrđenja 8 do b = 8.

## Koji preseci izazivaju neizbežan višak, §§4.9.4 i B.10

    python -I -B cut_families.py "../ztes-minimal" --compare porodice

Putanja vodi do korena istog izdanja v0.1.5 kao u B.9. Uz ovaj program ostavite cost_sets.py i fasciklu nove_provere. Opcija --write nove_porodice umesto --compare porodice zapisuje ponovljene rezultate u novu fasciklu.

- provera_prenosa.csv beleži 168 izvršenja u osnovnom i 136 novih izvršenja u uslovljenom režimu. Ista izvršenja grupisana su po preseku u cene_prenosa.csv. Položaji L, M i H odgovaraju trima intervalima koje određuju R3 i F3. Znak + znači da je O pre D, a znak − da je posle D. U datotekama je minus zapisan kao ASCII znak -.
- sve_potporodice.csv obuhvata 63 neprazne potporodice i 192 para potporodice i stvarnog preseka. Provera tih izbora je kombinatorna analiza raspoloživog znanja. Filtriranjem K_min > b ostaju dva reda. Stvarni je presek uvek jedini preostali srednji, uz sva četiri krajnja. Filtriranjem K_max > b dobija se 46 redova.
- vracanje.csv daje 32 odvojena testa. U svakom je porodici sa 136 redosleda vraćen tačno jedan isključeni redosled M−. Za stvarni M+ cena b tada raste sa dva na tri, a ukupna cena ostaje tri.

Kontrolni zbirovi svih ostalih datoteka nalaze se u SHA256SUMS. Navedene konačne provere dopunjuju dokaze u rukopisu.
