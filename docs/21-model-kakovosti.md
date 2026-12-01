# Model kakovosti in specifikacija merjenja aplikacije NIDiKo

## 1. Namen, obseg in postopek presoje (ISO/IEC 25040:2024)

**NIDiKo** je spletna aplikacija za usmerjanje uporabnikov pri razvoju digitalnih kompetenc. Presoja kakovosti je zasnovana po postopku **ISO/IEC 25040:2024** in modelu **ISO/IEC 25010:2023**.

- **Namen presoje:** Pred začetkom redne uporabe preveriti, ali jedrni uporabniški tok in zaščita osebnih podatkov izpolnjujeta opredeljena merila kakovosti.
- **Deležniki:** Končni uporabniki (študenti, zaposleni, starejši in začetniki brez osnovnega digitalnega predznanja), naročnik (fakulteta) ter razvojna ekipa.
- **Ciljna entiteta in obseg:**
  - *Vključeno:* glavni uporabniški tok (iskanje učne poti → samoocenjevalni vprašalnik → priporočilo začetne točke učenja) ter nadzor dostopa API končnih točk za uporabniške profile in napredek (`/api/users`, `/api/user-progress`). Ocenjevana revizija aplikacije (Git SHA) se zabeleži ob dejanski izvedbi meritve.
  - *Izključeno:* zunanji vmesnik za avtentikacijo Supabase ter vsebinska kakovost odgovorov generativnega AI pomočnika in sinteze govora.
- **Raven strogosti (*rigor*):** Srednja do visoka za jedrno logiko in zaupnost osebnih podatkov (avtomatizirani ponovljivi testi nad izolirano bazo), obremenitveni preizkus na namenski staging instanci.

### Umestitev v proces ISO/IEC 25040:2024

| Korak ISO/IEC 25040:2024 | Vsebina | Status v tej fazi |
| --- | --- | --- |
| **1. Opredelitev presoje** | Namen, deležniki, ciljna entiteta, obseg in zahteve strogosti | Izvedeno (ta dokument) |
| **2. Oblikovanje presoje** | Izbor karakteristik/podkarakteristik (ISO/IEC 25010:2023), metrike, kriteriji odločanja in verifikacija metrik | Izvedeno (ta dokument) |
| **3. Načrtovanje presoje** | Specifikacija okolja, testnih primerov, profilov obremenitve in protokolov merjenja | Izvedeno (ta dokument in [navodila za izvedbo](../tests/quality_assessment/README.md)) |
| **4. Izvedba presoje** | Zagon meritev, zbiranje zapisnikov in primerjava z mejnimi vrednostmi | **Ni še izvedeno (predmet naslednje faze)** |
| **5. Zaključek presoje** | Pregled rezultatov, končno poročilo o presoji in arhiviranje dokazil | **Ni še izvedeno (predmet naslednje faze)** |

---

## 2. Model kakovosti in utemeljitev izbire (ISO/IEC 25010:2023)

Iz modela **ISO/IEC 25010:2023** so za NIDiKo izbrane **štiri najpomembnejše karakteristike** in po ena podkarakteristika za vsako:

| Karakteristika | Podkarakteristika | Zahteva za NIDiKo |
| --- | --- | --- |
| **Funkcionalna primernost** (*Functional Suitability*) | **Funkcionalna pravilnost** (*Functional Correctness*) | Vprašalnik na podlagi uporabnikovih odgovorov ter zaporedne ali vzporedne strukture učne poti deterministično določi pričakovani začetni modul oziroma učno enoto. |
| **Učinkovitost delovanja** (*Performance Efficiency*) | **Časovno obnašanje** (*Time Behaviour*) | Zaledni API pri ciljni sočasni obremenitvi pravočasno obdela oddajo vprašalnika, da uporabnik brez motenj prejme priporočilo. |
| **Zmožnost interakcije** (*Interaction Capability*) | **Vključujočnost** (*Inclusivity*) | Uporabnik lahko celoten ključni tok od iskanja učne poti do odprtja priporočila izvede izključno s tipkovnico. |
| **Varnost** (*Security*) | **Zaupnost** (*Confidentiality*) | Uporabniški profili in napredek (`/api/users`, `/api/user-progress`) so dostopni izključno avtenticiranemu lastniku z veljavno podpisanim žetonom JWT. |

### Utemeljitev izbire

1. **Funkcionalna primernost (Funkcionalna pravilnost):** Priporočilo začetne točke je osrednja vrednost aplikacije NIDiKo. Napačna obdelava predpogojev ali vzporednih skupin uporabnika usmeri na pretežko ali že osvojeno vsebino.
2. **Učinkovitost delovanja (Časovno obnašanje):** Oddaja samoocene (`POST /api/assessments/evaluate`) je sinhrona prelomna točka toka, kjer uporabnik čaka na izračun priporočila. Ob sočasni uporabi (npr. skupina v učilnici ali delavnici) lahko zamiki neposredno poslabšajo uporabniško izkušnjo.
3. **Zmožnost interakcije (Vključujočnost):** NIDiKo je izrecno namenjen širokemu krogu uporabnikov, vključno s starejšimi in osebami z gibalnimi ali vidnimi ovirami, ki se zanašajo na navigacijo s tipkovnico. Ena sama nedostopna komponenta v verigi lahko prekine celoten tok.
4. **Varnost (Zaupnost):** Sistem hrani osebne podatke (ime, e-pošta) in zgodovino znanja uporabnikov. Pretekli varnostni pregled ([ZK poročilo](ZK_porocilo_kakovost_NIDiKo.md)) je razkril vrzeli v avtorizaciji in preverjanju podpisa JWT, zato je zaupnost kritična pred produkcijsko uporabo.

**Zakaj ostale karakteristike niso vključene:** *Združljivost* in *Prilagodljivost* sta v tej fazi manj kritični, saj gre za enotno spletno aplikacijo (REST API + brskalnik). *Zanesljivost* in *Vzdrževalnost* sta že delno pokriti z obstoječim CI testiranjem (enotski, integracijski in vzdržljivostni testi), *Varnost pred tveganji (Safety)* pa za izobraževalno spletno aplikacijo ni primarno tveganje.

---

## 3. Specifikacija merjenja

Za vse štiri metrike velja enotna normirana oblika $X = \frac{A}{B} \times 100\,\%$ (enota `%`, območje `0–100 %`, višja vrednost pomeni boljšo kakovost).

| Podkarakteristika | Metrika ($A / B$) | Meja za uspeh (PASS) | Pogojna ocena / FAIL | Način merjenja |
| --- | --- | --- | --- | --- |
| **Funkcionalna pravilnost** | Delež pravilno ocenjenih testnih primerov ($A$: pravilni primeri, $B = 8$) | **100 %** (8/8) | $< 100\,\%$ → **FAIL** | Avtomatiziran API preizkus `F01–F08` (`local_assessment.py`) |
| **Časovno obnašanje** | Delež veljavnih uspešnih oddaj v $\le 400\,\text{ms}$ v stabilni fazi ($A$: oddaje `HTTP 200` v $\le 400\,\text{ms}$, $B$: vse oddaje v stabilni fazi) | **$\ge 99\,\%$** | $95\text{–}98{,}99\,\%$ → **POGOJNO** (potrebna optimizacija); $< 95\,\%$ → **FAIL** | Obremenitveni test Locust + `oceni_cas.py` nad stagingom |
| **Vključujočnost** | Delež ključnih korakov toka, izvedljivih samo s tipkovnico ($A$: uspešni koraki, $B = 5$) | **100 %** (5/5) | $< 100\,\%$ → **FAIL** | Avtomatiziran brskalniški preizkus `T01–T05` (`local_assessment.py`) |
| **Zaupnost** | Delež pravilno zavrnjenih nepooblaščenih API zahtevkov ($A$: zahtevki z `HTTP 401`/`403`, $B = 6$) | **100 %** (6/6) | $< 100\,\%$ → **FAIL** | Avtomatiziran negativni varnostni preizkus `S01–S06` (`local_assessment.py`) |

**Pravilo skupnega odločanja (ISO/IEC 25040):** Ocenjevalna enota opravi presojo kakovosti kot **PASS** samo, če vse štiri metrike hkrati dosežejo mejo za uspeh (`PASS`). Če je vsaj ena metrika `FAIL` (ali `Časovno obnašanje` pade v pogojno območje brez odobritve tveganja), je skupna ocena **FAIL** in je pred predajo v redno uporabo potrebna odprava neskladij.

### 3.1 Funkcionalna pravilnost — podrobnost merjenja

- **Orodje in okolje:** Skripta `tests/quality_assessment/local_assessment.py` nad lokalno instanco FastAPI in izolirano testno bazo MongoDB s sintetičnimi strukturami `quality_seq` (zaporedna modula `a` → `b`) ter `quality_parallel` (vzporedna modula `a`, `b` v isti skupini `quality_pair`, ki sta predpogoj za stopnjo `c`).
- **Testni primeri (`F01–F08`):** Preko `POST /api/assessments/evaluate` se preverijo izidi za `start_module_id`, `start_learning_unit_id`, `recommended_next_modules` in `recommended_next_learning_units`:
  - `F01`: `quality_seq`, odgovora `a=True, b=True` → pričakovano `[None, None]` (vse pokrito).
  - `F02`: `quality_seq`, odgovor `a=False` → pričakovano `['quality_module_a', 'quality_unit_a']`.
  - `F03`: `quality_seq`, odgovora `a=True, b=False` → pričakovano `['quality_module_b', 'quality_unit_b']`.
  - `F04`: `quality_parallel`, odgovora `a=False, b=True` → pričakovano `['quality_module_a', 'quality_unit_a']`.
  - `F05`: `quality_parallel`, odgovora `a=True, b=False` → pričakovano `['quality_module_b', 'quality_unit_b']`.
  - `F06`: `quality_parallel`, odgovora `a=False, b=False` → pričakovano `['quality_module_a', 'quality_unit_a']` (prvi nepokriti modul skupine).
  - `F07`: `quality_parallel`, odgovori `a=True, b=True, c=False` → pričakovano `['quality_module_c', 'quality_unit_c']` (prehod na naslednjo stopnjo po opravljeni vzporedni skupini).
  - `F08`: `quality_parallel`, odgovori `a=True, b=True, c=True` → pričakovano `[None, None]`.

### 3.2 Časovno obnašanje — podrobnost merjenja

- **Orodje in okolje:** Obremenitveni generator Locust (`tests/performance/scripts/run_endurance.py` s profilom `tests/quality_assessment/locust-profil.json`) proti izolirani instanci staginga (CX23, en proces Uvicorn) z namensko bazo MongoDB (`up_001`, 14 vprašanj) in pripravljenim glasovnim predpomnilnikom.
- **Profil obremenitve:** Postopni dvig po 1 uporabnika/s na **100 sočasno aktivnih mest** (40 mest z besedilnim AI pomočnikom, od tega 5 tudi z glasovno pomočjo), 5 minut ogrevanja, **20 minut stabilne faze** (v kateri se zbirajo vzorci za metriko) in 2 minuti zaključnega opazovanja.
- **Izračun in veljavnost meritve:** Skripta `tests/quality_assessment/oceni_cas.py` na podlagi `manifest.json`, `summary.json` in `events.jsonl` najprej preveri veljavnost zagona (pravilni parametri profila, popolno trajanje, stabilna populacija 100 mest brez vrzeli, brez usodnih ali prekinjenih zapisov ter prisotnost skupine `ordinary/evaluate`), nato pa izračuna delež zahtev `ordinary/evaluate` (`POST /api/assessments/evaluate`), ki so vrnile veljaven `HTTP 200` v $\le 400\,\text{ms}$.

### 3.3 Vključujočnost — podrobnost merjenja

- **Orodje in okolje:** Brskalniški preizkus s Playwrightom (Chrome/Chromium, ločljivost `1280×850`, lokalna produkcijska gradnja frontenda in lokalni backend v `local_assessment.py`).
- **Preizkušeni koraki (`T01–T05`), izvedeni izključno s tipkami `Tab`, `Enter` in `Space` (vnos iskalnega niza z običajnim tipkanjem):**
  - `T01`: Premik na povezavo *Iskanje*, vpis `umetna inteligenca` in odprtje zadetka *Iskanje informacij z umetno inteligenco*.
  - `T02`: Premik na gumb *Odpri vprašalnik* in odprtje vprašalnika.
  - `T03`: Izbira odgovora *Da* (`Space`), prehod na naslednje vprašanje in izbira odgovora *Ne*.
  - `T04`: Premik na gumb *Zaključi* in oddaja vprašalnika (`HTTP 200`).
  - `T05`: Premik na priporočeni začetni modul na strani učne poti in odprtje njegovih podrobnosti.
- Če korak `T01` odpove, skripta neposredno odpre učno pot za ločeno preverjanje korakov `T02–T05` (korak `T01` pri tem obdrži oceno `FAIL`).

### 3.4 Zaupnost — podrobnost merjenja

- **Orodje in okolje:** Avtomatiziran modul `assess_security()` v `local_assessment.py` nad lokalnim backendom (z nastavljeno testno skrivnostjo `SUPABASE_JWT_SECRET`) in dvema sintetičnima uporabnikoma v testni bazi MongoDB (`quality_victim_user` in `quality_other_user`).
- **Negativni varnostni scenariji (`S01–S06`):** Vsak klic mora preprečiti nepooblaščen dostop ali spremembo s statusom `HTTP 401` ali `HTTP 403`:
  - `S01`: `GET /api/users/quality_victim_user` brez glave `Authorization` (zaščita osebnih podatkov in vdelanega napredka).
  - `S02`: `PUT /api/users/quality_victim_user` brez glave `Authorization` (preprečitev nepooblaščenega spreminjanja profila).
  - `S03`: `GET /api/user-progress/quality_victim_user` brez glave `Authorization`.
  - `S04`: `GET /api/user-progress/quality_victim_user` s ponarejenim žetonom JWT (podpisanim z napačnim ključem za žrtev `auth_quality_victim`).
  - `S05`: `GET /api/users/by-auth/auth_quality_victim` s ponarejenim žetonom JWT.
  - `S06`: `GET /api/user-progress/quality_victim_user` z veljavnim žetonom JWT drugega uporabnika (`auth_quality_other` — preprečitev IDOR/BOLA).

---

## 4. Verifikacija metrik (veljavnost, merljivost in utemeljitev mej)

| Metrika | 1. Ali res meri izbrano podkarakteristiko? | 2. Ali jo je mogoče izmeriti na projektu? | 3. Na čem temelji mejna vrednost? |
| --- | --- | --- | --- |
| **Funkcionalna pravilnost** (`F01–F08`) | **Da, z omejenim obsegom.** Neposredno preverja ustreznost priporočilnega izračuna za zaporedne in vzporedne korake. *Omejitev:* pokriva raven `learning_path` in fiksno strukturo, ne pa ravni `module`/`learning_unit` ali podvajanja vprašanj. | **Da (deterministično lokalno).** Vsi podatki in koda so v repozitoriju; potrebni sta le lokalna MongoDB in zagon FastAPI brez zunanjih storitev. | Deterministična pravila v [logiki vprašalnika](14-logika-vprasalnika.md): napačen izračun uporabnika usmeri na napačno učno vsebino, zato je zahtevana **100 %** pravilnost. |
| **Časovno obnašanje** (`ordinary/evaluate` $\le 400\,\text{ms}$) | **Pretežno da.** Meri odzivni čas oddaje pod realno mešano obremenitvijo. *Omejitev:* števec zahteva tudi veljaven `HTTP 200` (dotik *Zanesljivosti*) in meri zgolj strežniški API, ne časa omrežnega prenosa in izrisa UI v brskalniku. | **Pogojno.** Ni merljiva zgolj lokalno; zahteva izolirano instanco staginga CX23, namensko bazo MongoDB, veljavne kvote Azure (40 % AI + 5 % glas) ter premor CI/CD (`STAGING_DEPLOY_PAUSED=true`). | Nielsenova ergonomska meja 1,0 s za ohranjanje toka misli (API prag **$\le 400\,\text{ms}$** pusti rezervo za omrežje in izris UI), standardna **p99** SLA praksa ($\ge 99\,\%$) ter profil 100 mest iz [načrta sistemskega testiranja](17-nacrt-sistemskega-testiranja.md). |
| **Vključujočnost** (`T01–T05` s tipkovnico) | **Delno (ključni pogoj).** Tipkovnična dostopnost je nujen pogoj za uporabnike s podpornimi tehnologijami, vendar *Vključujočnost* v ISO/IEC 25010:2023 zajema tudi vidnost fokusa, barvni kontrast, podporo bralnikom zaslona in razumljivost jezika, česar ta metrika ne meri. | **Da (deterministično lokalno).** Lokalni vsebnik MongoDB, gradnja frontenda in brskalnik Chrome/Chromium zadostujejo za ponovljivo izvedbo. | Kriterij **WCAG 2.2 SC 2.1.1 Keyboard (raven A)** kot minimalna zahteva dostopnosti ter verižna odvisnost toka (ena ovira onemogoči zaključek, zato **5/5**). |
| **Zaupnost** (`S01–S06` zavrnjeni dostopi) | **Da, na ravni nadzora dostopa API.** Neposredno meri uveljavljanje avtentikacije, preverjanje podpisa JWT in ločevanje podatkov med uporabniki. *Omejitev:* ne preverja šifriranja podatkov v bazi, varnosti prenosa TLS ali izpostavljenosti infrastrukturnih vrat. | **Da (deterministično lokalno).** Lokalno pognan backend s testnim `SUPABASE_JWT_SECRET` in dvema sintetičnima uporabnikoma v MongoDB omogoča popolno preveritev brez zunanjega Supabase. | **OWASP API Security Top 10:2023** (**API1: BOLA/IDOR** in **API2: Broken Authentication**) ter načelo ničelne tolerance do uhajanja osebnih podatkov (**100 % / 6 od 6**). |

---

## 5. Načrt prihodnje izvedbe (ISO/IEC 25040 Korak 3)

Meritve se v tej fazi **še ne izvedejo**. V naslednji fazi presoje bodo izvedene po naslednjem vrstnem redu:

1. Zabeležiti ocenjevano revizijo aplikacije (Git commit SHA) in pripraviti čisto okolje po [navodilih za izvedbo presoje](../tests/quality_assessment/README.md).
2. Izvesti lokalni sklop (`tests/quality_assessment/local_assessment.py`), ki ustvari zapisnike `funkcionalna-pravilnost.json`, `varnost-zaupnost.json` in `tipkovnica.json` skupaj s posnetki zaslona.
3. Izvesti obremenitveno meritev na izoliranem stagingu s profilom `tests/quality_assessment/locust-profil.json` ter jo ovrednotiti z `tests/quality_assessment/oceni_cas.py`.
4. Rezultate ovrednotiti po pravilu iz 3. poglavja in zaključiti presojo v končnem poročilu (Korak 4 in Korak 5 ISO/IEC 25040:2024).

---

## 6. Standardi in referenčni viri

- [ISO/IEC 25010:2023 – Systems and software engineering — Product quality model](https://www.iso.org/standard/78176.html)
- [ISO/IEC 25040:2024 – Systems and software engineering — Quality evaluation framework](https://www.iso.org/standard/83467.html)
- [W3C WCAG 2.2 – Success Criterion 2.1.1 Keyboard (Level A)](https://www.w3.org/TR/WCAG22/#keyboard)
- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
- [Jakob Nielsen – Response Times: The 3 Important Limits](https://www.nngroup.com/articles/response-times-3-important-limits/)
- Projektna dokumentacija: [Logika vprašalnika](14-logika-vprasalnika.md), [Načrt vzdržljivostnega testiranja](17-nacrt-sistemskega-testiranja.md), [Poročilo o kakovosti in varnostni presoji](ZK_porocilo_kakovost_NIDiKo.md), [Navodila za izvedbo meritev](../tests/quality_assessment/README.md)
