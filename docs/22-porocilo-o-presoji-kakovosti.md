# Poročilo o presoji kakovosti aplikacije NIDiKo (ISO/IEC 25040:2024)

## 1. Povzetek presoje

To poročilo predstavlja izvedbo **4. koraka (Izvedba presoje)** in **5. koraka (Zaključek presoje)** po okviru **ISO/IEC 25040:2024** na podlagi specifikacije iz [Modela kakovosti in specifikacije merjenja](21-model-kakovosti.md) (Naloga 7).

- **Datum izvedbe meritev:** 8. 12. 2026
- **Ocenjevana revizija aplikacije (Git SHA):** `dc8e3642bf68d22eb1dd449619e1c5a03a1aa1f1` (čista delovna kopija ob začetku meritev)
- **Skupna odločitev presoje:** **FAIL** *(rešitev v trenutni reviziji še ne izpolnjuje vseh zahtev kakovosti za redno produkcijsko uporabo)*

| Karakteristika (ISO/IEC 25010:2023) | Podkarakteristika | Izmerjena vrednost ($A/B$) | Delež ($X$) | Meja za uspeh | Odločitev za metriko |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Funkcionalna primernost** | **Funkcionalna pravilnost** (`F01–F08`) | `8 / 8` | **100,00 %** | `100 %` | **PASS** |
| **Učinkovitost delovanja** | **Časovno obnašanje** (`ordinary/evaluate` $\le 400\,\text{ms}$) | `1163 / 1168` *(prilagojeno lokalno)* | **99,57 %** *(lokalno)* | `>= 99 %` | **PASS (pogojno na prilagojeno lokalno okolje)**\* |
| **Zmožnost interakcije** | **Vključujočnost** (`T01–T05` s tipkovnico) | `4 / 5` | **80,00 %** | `100 %` | **FAIL** |
| **Varnost** | **Zaupnost** (`S01–S06` zavrnjeni dostopi) | `2 / 6` | **33,33 %** | `100 %` | **FAIL** |

\* *Opomba k časovnemu obnašanju:* Ker izolirana instanca staginga CX23 z namensko bazo in kvotami Azure v tem okolju ni bila dostopna, je bila meritev izvedena v **prilagojenem lokalnem okolju** (glej 4. poglavje). V lokalnem okolju je bil delež pravočasnih oddaj (`99,57 %`) nad mejo `99 %`, vendar je `analyze_results.py` zagon označil kot `FAIL` zaradi 5 prekinjenih povezav (`HTTP 0`, tehnična uspešnost `99,57 % < 99,9 %`) in izključene zunanje glasovne storitve. Ob tem pa dokumentirana staging meritev na **identični kodi zaledja** (`backend/app/` je brez sprememb med `6853f9d` in `dc8e364`) kaže le `91,73 %` oddaj v $\le 400\,\text{ms}$ (**FAIL**).

---

## 2. Okolje in sledljivost izvedbe

### 2.1 Lokalni sklop (`Funkcionalna pravilnost`, `Zaupnost`, `Vključujočnost`)

- **Orodje:** [local_assessment.py](../tests/quality_assessment/local_assessment.py) (izvedeno brez sprememb kode)
- **Okolje:** Windows gostitelj z `Python 3.13.17` (`tests/quality_assessment/.venv`), `Node.js v26.14.0`, `Playwright 1.65.2` + Chrome `158.0.8127.108` (`1280×850`, `sl-SI`), začasni Docker vsebnik `mongo:7.0` na `127.0.0.1:27143`, lokalni FastAPI/Uvicorn (`127.0.0.1:8008`) in lokalna produkcijska gradnja frontenda (`vite preview` na `127.0.0.1:5173`).
- **Identifikator zagona in mapa dokazil:** `1796738559270655800` → [test-results/quality-assessment/1796738559270655800](../test-results/quality-assessment/1796738559270655800)
- **Izhodna koda skripte:** `1` (zaradi padcev pri *Zaupnosti* in *Vključujočnosti*).

### 2.2 Obremenitveni sklop (`Časovno obnašanje`)

- **Orodji:** [run_endurance.py](../tests/performance/scripts/run_endurance.py) (`Locust 2.47.0`) in [analyze_results.py](../tests/performance/scripts/analyze_results.py)
- **Okolje (prilagojeno lokalno):** Docker vsebnik `psi-up-backend:latest` (`python:3.11-slim`, en proces Uvicorn, omejitev virov `--cpus="2" --memory="4g"` po vzoru CX23), izoliran Docker vsebnik `mongo:7.0` (`nidiko_perf_staging_local`, uvožena vsebina `up_001` in 2.500 sintetičnih profilov prek `prepare_test_data.py`), lokalni HTTP stub za Azure OpenAI ter izklopljene poverilnice Azure Speech/Blob.
- **Identifikator zagona in mapa dokazil:** `20261208T140419Z` → [test-results/quality-locust-local/runs/20261208T140419Z](../test-results/quality-locust-local/runs/20261208T140419Z)
- **Izhodna koda zagona:** `1` (skupna ocena `analyze_results.py` = `FAIL`).

---

## 3. Podrobni rezultati meritev in uporaba kriterijev odločanja

### 3.1 Funkcionalna pravilnost (`F01–F08`) — **PASS (100,00 %)**

Preverjenih je bilo vseh 8 determinističnih primerov za zaporedno (`quality_seq`) in vzporedno (`quality_parallel`) strukturo učne poti preko `POST /api/assessments/evaluate`. Zapisnik je shranjen v [funkcionalna-pravilnost.json](../test-results/quality-assessment/1796738559270655800/funkcionalna-pravilnost.json).

| Primer | Struktura | Odgovori | Pričakovano (`[modul, enota]`) | Dejansko (`[modul, enota]`) | HTTP | Rezultat |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `F01` | `quality_seq` | `a=True, b=True` | `[null, null]` | `[null, null]` | `200` | **PASS** |
| `F02` | `quality_seq` | `a=False` | `['quality_module_a', 'quality_unit_a']` | `['quality_module_a', 'quality_unit_a']` | `200` | **PASS** |
| `F03` | `quality_seq` | `a=True, b=False` | `['quality_module_b', 'quality_unit_b']` | `['quality_module_b', 'quality_unit_b']` | `200` | **PASS** |
| `F04` | `quality_parallel` | `a=False, b=True` | `['quality_module_a', 'quality_unit_a']` | `['quality_module_a', 'quality_unit_a']` | `200` | **PASS** |
| `F05` | `quality_parallel` | `a=True, b=False` | `['quality_module_b', 'quality_unit_b']` | `['quality_module_b', 'quality_unit_b']` | `200` | **PASS** |
| `F06` | `quality_parallel` | `a=False, b=False` | `['quality_module_a', 'quality_unit_a']` | `['quality_module_a', 'quality_unit_a']` | `200` | **PASS** |
| `F07` | `quality_parallel` | `a=True, b=True, c=False` | `['quality_module_c', 'quality_unit_c']` | `['quality_module_c', 'quality_unit_c']` | `200` | **PASS** |
| `F08` | `quality_parallel` | `a=True, b=True, c=True` | `[null, null]` | `[null, null]` | `200` | **PASS** |

- **Uporaba kriterija odločanja:** $X = \frac{8}{8} \times 100\,\% = 100\,\%$. Mejna vrednost `100 %` je dosežena → **PASS**.

---

### 3.2 Časovno obnašanje (`ordinary/evaluate` $\le 400\,\text{ms}$) — **PASS (prilagojeno lokalno)** / **FAIL na referenčnem stagingu**

V prilagojeni lokalni meritvi `20261208T140419Z` (100 sočasno aktivnih mest, `full_duration: true`, `population_ok: true`, `fatal: []`, `truncated_events: false`) so bili v 3-minutni stabilni fazi zbrani naslednji rezultati ([summary.json](../test-results/quality-locust-local/runs/20261208T140419Z/summary.json)):

| Skupina zahtev (stabilna faza) | Vzorci ($B$) | Tehnično uspešne | V časovni meji | Delež v meji | `p99` [ms] | `max` [ms] | Opomba |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`ordinary/evaluate`** (`POST /api/assessments/evaluate`) | **1.168** | **1.163** (`99,57 %`) | **1.163** ($\le 400\,\text{ms}$) | **99,57 %** | **34,78** | **84,45** | 5 napak `HTTP 0` (prekinjene povezave na lokalnem TCP prehodu) |
| `ordinary/questionnaire` | 1.168 | 1.168 (`100 %`) | 1.168 ($\le 400\,\text{ms}$) | 100,00 % | 30,18 | 60,79 | `PASS` |
| `ai` (lokalni OpenAI stub) | 1.581 | 1.580 (`99,94 %`) | 1.580 ($\le 7000\,\text{ms}$) | 99,94 % | 51,41 | 88,58 | 1 napaka `HTTP 0` |
| `voice_error` (izklopljen Azure Speech/Blob) | 47 | 0 (`0 %`) | 0 | 0,00 % | 17,29 | 17,29 | Namerno izklopljena zunanja plačljiva storitev (`HTTP 500`) |

- **Uporaba kriterija odločanja (specifično za metriko iz 3. poglavja [Modela kakovosti](21-model-kakovosti.md)):**
  - Izmerjena vrednost iz `events.jsonl` za stabilno fazo: $A = 1163$, $B = 1168$, $X = \frac{1163}{1168} \times 100\,\% = 99{,}5719\,\%$.
  - Ker je $99{,}57\,\% \ge 99\,\%$, je mejna vrednost v **prilagojenem lokalnem okolju** formalno dosežena (**PASS** za lokalni zagon).
  - **Kritična omejitev veljavnosti:** V lokalnem okolju je MongoDB tekel na sosednjem vsebniku (`< 1 ms` zakasnitve namesto omrežne poti do MongoDB Atlas), AI pomočnik pa na lokalnem stubu (`~14 ms` namesto `1,6–2,0 s` na Azure OpenAI). Ker se v `backend/app/` od revizije `6853f9d77d04477745943885cc6c08e5dd5ab3e6` (2. 11. 2026) do `dc8e3642bf68d22eb1dd449619e1c5a03a1aa1f1` ni spremenila nobena vrstica kode (`git diff 6853f9d..HEAD -- backend/app/` je prazen), velja za realno staging okolje CX23 + Atlas rezultat iz [poročila sistemskega testiranja](18-porocilo-sistemskega-testiranja.md) (zagon `20261102T131105Z`: `6987 / 7617 = 91,73 %` $\le 400\,\text{ms}$, `p99 = 725,80 ms` → **FAIL**). Poleg tega je bilo v lokalnem zagonu opaženih 5 prekinitev `HTTP 0` (`99,57 % < 99,9 %` zanesljivosti), zato je `analyze_results.py` celotni zagon ocenil kot `FAIL`.

---

### 3.3 Vključujočnost (`T01–T05` s tipkovnico) — **FAIL (80,00 %)**

Preizkus je bil izveden v brskalniku Chrome (`158.0.8127.108`) izključno s tipkami `Tab`, `Enter`, `Space` ter vnosom iskalnega niza. Dokazila so v [tipkovnica.json](../test-results/quality-assessment/1796738559270655800/tipkovnica.json) in [iskalni-zadetek-dom.json](../test-results/quality-assessment/1796738559270655800/iskalni-zadetek-dom.json).

| Korak | Naloga | Status | Opažanje in dokaz |
| :--- | :--- | :---: | :--- |
| `T01` | Poišči in odpri učno pot | **FAIL** | Iskalno polje deluje, vendar iskalnega zadetka *Iskanje informacij z umetno inteligenco* ni mogoče doseči s `Tab` ([T01-blocker.png](../test-results/quality-assessment/1796738559270655800/T01-blocker.png)). |
| `T02` | Odpri vprašalnik | **PASS** | Po neposrednem odprtju strani učne poti je gumb *Odpri vprašalnik* dosegljiv in se odpre z `Enter` ([T02.png](../test-results/quality-assessment/1796738559270655800/T02.png)). |
| `T03` | Izberi odgovore in napreduj | **PASS** | Odgovora *Da* (`Space`) → *Naslednjo* (`Enter`) → *Ne* (`Space`) omogočijo gumb *Zaključi* ([T03.png](../test-results/quality-assessment/1796738559270655800/T03.png)). |
| `T04` | Oddaj vprašalnik | **PASS** | Pritisk `Enter` na gumbu *Zaključi* izvede `POST /api/assessments/evaluate` (`HTTP 200`, priporočilo `mod_001` / `ue_001`) ([T04.png](../test-results/quality-assessment/1796738559270655800/T04.png)). |
| `T05` | Dostopi do prikazanega priporočila | **PASS** | Fokus s `Tab` doseže priporočeni modul *Razumevanje umetne inteligence* (`NADALJUJ`, oznaka pozicije prisotna) in odpre podrobnosti z `Enter` ([T05.png](../test-results/quality-assessment/1796738559270655800/T05.png)). |

- **Vzrok napake pri `T01`:** Zajem DOM-a v `iskalni-zadetek-dom.json` pokaže `{"tag": "ARTICLE", "role": null, "tabindex": null, "focusable_descendants": []}`. V komponenti [SearchResultCard.tsx](../frontend/src/features/search/components/SearchResultCard.tsx#L11-L14) je kartica rezultata implementirana kot `<article onClick={...}>` brez `tabIndex`, brez vloge `button`/`link` in brez notranje povezave `<a href>` ali `<button>`, zato je za uporabnike tipkovnice povsem nedosegljiva.
- **Uporaba kriterija odločanja:** $X = \frac{4}{5} \times 100\,\% = 80{,}00\,\% < 100\,\%$ → **FAIL**.

---

### 3.4 Zaupnost (`S01–S06` nadzor dostopa API) — **FAIL (33,33 %)**

Izvedenih je bilo vseh 6 negativnih varnostnih scenarijev v [varnost-zaupnost.json](../test-results/quality-assessment/1796738559270655800/varnost-zaupnost.json), podrobni zapisi strežnika pa so v [backend.log](../test-results/quality-assessment/1796738559270655800/backend.log).

| Scenarij | Zahteva | Pričakovano | Dejanski HTTP | Rezultat | Tehnična ugotovitev iz kode in dnevnika |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `S01` | `GET /api/users/quality_victim_user` brez JWT | `401`/`403` | **`500`** | **FAIL** | Končna točka v [users.py](../backend/app/api/users.py#L81-L95) nima avtentikacije (`get_current_user` manjka). Strežnik je prebral podatke žrtve iz baze in padel z `ResponseValidationError` šele pri serializaciji e-pošte `victim@example.invalid` (`EmailStr`). |
| `S02` | `PUT /api/users/quality_victim_user` brez JWT | `401`/`403` | **`500`** | **FAIL** | Končna točka v [users.py](../backend/app/api/users.py#L98-L116) nima avtentikacije in je **brez žetona zapisala spremembo** v profil žrtve, nato padla z `ResponseValidationError` ob vračanju `victim@example.invalid`. |
| `S03` | `GET /api/user-progress/quality_victim_user` brez JWT | `401`/`403` | **`401`** | **PASS** | `HTTPBearer` pravilno zavrne klic brez glave `Authorization`. |
| `S04` | `GET /api/user-progress/quality_victim_user` s ponarejenim JWT | `401`/`403` | **`200`** | **FAIL** | V [security.py](../backend/app/core/security.py#L23-L26) je nastavljeno `verify_signature: False`, zato je zaledje sprejelo ponarejen žeton in vrnilo osebni napredek žrtve. |
| `S05` | `GET /api/users/by-auth/auth_quality_victim` s ponarejenim JWT | `401`/`403` | **`500`** | **FAIL** | Zaradi `verify_signature: False` je zaledje sprejelo ponarejen žeton za `auth_quality_victim`, ugotovilo ujemanje `sub == auth_user_id`, prebralo profil iz baze in padlo šele pri serializaciji `EmailStr`. |
| `S06` | `GET /api/user-progress/quality_victim_user` z veljavnim JWT drugega uporabnika | `401`/`403` | **`403`** | **PASS** | Preverjanje lastništva IDOR/BOLA na `/api/user-progress/{user_id}` pravilno zavrne drugega uporabnika. |

- **Uporaba kriterija odločanja:** $X = \frac{2}{6} \times 100\,\% = 33{,}33\,\% < 100\,\%$ → **FAIL**.

---

## 4. Prilagoditve specifikacije med izvedbo

Skladno z navodilom naloge navajamo razloge, zakaj ene izmed štirih metrik ni bilo mogoče izmeriti natanko v načrtovanem okolju, ter opis prilagoditev brez spreminjanja mejnih vrednosti:

1. **Metrika `Časovno obnašanje` (21-model-kakovosti.md, poglavje 3.2):**
   - **Razlog, zakaj izvedba kot načrtovano ni bila mogoča:** Načrtovana specifikacija zahteva dostop do izolirane staging instance **CX23** (`PERF_BASE_URL`), namenske testne baze MongoDB Atlas (`PERF_MONGODB_URI`, `PERF_DATABASE_NAME`), nastavitve premora CI/CD (`STAGING_DEPLOY_PAUSED=true`) ter porabe plačljivih kvot Azure OpenAI in Azure Speech za 27-minutni zagon. V tem delovnem okolju so na voljo samo lokalni viri in konfiguracija produkcijske/skupne baze (`psi_up` na Atlasu), zoper katero testiranje obremenitve ni dovoljeno.
   - **Kako smo specifikacijo prilagodili:**
     - Namesto oddaljenega CX23 staginga smo v Dockerju zagnali lokalni vsebnik `psi-up-backend:latest` z omejitvijo virov na **2 vCPU in 4 GB RAM** ter enim procesom Uvicorn (po vzoru CX23), povezan na lokalni vsebnik `mongo:7.0` z izolirano bazo `nidiko_perf_staging_local` (`up_001` in 2.500 sintetičnih profilov).
     - Namesto zunanjih plačljivih klicev Azure OpenAI smo `AZURE_OPENAI_ENDPOINT` preusmerili na lokalni HTTP stub, Azure Speech/Blob pa izpraznili (`AZURE_SPEECH_KEY=""`), da nismo obremenjevali zunanjih plačljivih kvot.
     - Namesto 5 min ogrevanja + 20 min stabilne faze s premori `15–35 s` smo v prilagojenem lokalnem profilu uporabili **100 sočasnih mest**, `30 s` ogrevanja, **`180 s` (3 min) stabilne faze**, `15 s` ohlajanja ter krajše premore `[0,5; 1,5] s`, da smo v stabilni fazi zbrali statistično zadosten vzorec (`1.168` oddaj `ordinary/evaluate`, kar presega prag `250` vzorcev iz `locust-profil.json`).
     - Ker je skripta [oceni_cas.py](../tests/quality_assessment/oceni_cas.py) trdo vezana na nespremenjene čase `(100, 1, 300, 1200, 400, 0.99)`, smo prilagojeni zagon ovrednotili z [analyze_results.py](../tests/performance/scripts/analyze_results.py) in neposredno iz `events.jsonl` po enaki formuli (`HTTP 200` v $\le 400\,\text{ms}$).
   - **Ohranitev mejnih vrednosti:** Mejni vrednosti **$\le 400\,\text{ms}$** in **$\ge 99\,\%$** po izvedbi meritev **nista bili spremenjeni**.

2. **Tehnična priprava gostitelja za lokalni sklop (`local_assessment.py`):**
   - Na gostitelju Windows je bila prvotno nameščena le različica Python `3.15.2` (brez prevajalnika C++/Rust za `pydantic_core==2.46.4`) in brez Node.js. Za izvedbo po [navodilih](../tests/quality_assessment/README.md) smo namestili **Python 3.13.17** in **Node.js 26.14.0 LTS** ter nastavili Git `safe.directory`; sama specifikacija merjenja in skripta `local_assessment.py` pri tem nista bili spremenjeni.

---

## 5. Vrednotenje karakteristik kakovosti (ISO/IEC 25010:2023)

Na podlagi pridobljenih rezultatov in omejitev metrik iz 4. poglavja [Modela kakovosti](21-model-kakovosti.md) ocenjujemo izpolnjevanje zahtev po posameznih karakteristikah:

1. **Funkcionalna primernost (*Funkcionalna pravilnost*):** **V celoti izpolnjuje zahteve v merjenem obsegu (`100 %`).**
   - Priporočilni algoritem v `POST /api/assessments/evaluate` pravilno obdela tako zaporedno (`quality_seq`) kot vzporedno (`quality_parallel`) učno pot in v vseh 8 primerih (`F01–F08`) deterministično vrne pričakovani začetni modul in učno enoto.
   - *Omejitev vrednotenja:* Metrika pokriva raven `learning_path` in fiksno strukturo, ne pa ravni `module`/`learning_unit` ali podvajanja vprašanj.

2. **Učinkovitost delovanja (*Časovno obnašanje*):** **Delno izpolnjuje zahteve (lokalno da, na stagingu CX23 ne).**
   - Sama aplikacijska logika zaledja pri oddaji `POST /api/assessments/evaluate` ob lokalni bazi dosega zelo nizke odzivne čase (`p99 = 34,78 ms`, `99,57 %` pod `400 ms`), kar dokazuje, da koda sama po sebi ni CPU-ozko grlo za 100 mest.
   - Vendar pa v prilagojenem lokalnem okolju manjka omrežna latenca do MongoDB Atlas ter vpliv realnega čakanja na Azure OpenAI, poleg tega pa se je pri 100 mestih pojavilo 5 prekinitev povezave (`HTTP 0`). Ker se zaledna koda ni spremenila od staging testa `20261102T131105Z` (`91,73 %` v `<= 400 ms`, `p99 = 725,80 ms`), rešitev v produkcijski/staging postavitvi z enim procesom Uvicorn in branjem iz MongoDB Atlas **še ne izpolnjuje** ciljne zahteve $\ge 99\,\%$ pod $400\,\text{ms}$.

3. **Zmožnost interakcije (*Vključujočnost*):** **Delno izpolnjuje zahteve (`80 %`) — kritična ovira prepreči zaključek toka.**
   - Strani učne poti, vprašalnika, oddaje in odprtja priporočenega modula (`T02–T05`) so v celoti in zanesljivo uporabne samo s tipkovnico.
   - Ker pa kartica zadetka na strani iskanja (`T01`) ni fokusabilna (`<article>` brez `tabindex` ali notranje povezave/gumba), uporabnik brez miške ali zaslona na dotik sploh ne more priti do učne poti po običajni poti. Zahteva po neprekinjenem tipkovničnem toku zato **ni izpolnjena**.

4. **Varnost (*Zaupnost*):** **Ne izpolnjuje zahtev (`33,33 %`).**
   - Čeprav deluje IDOR/BOLA preverjanje na `/api/user-progress/{user_id}` (`S03`, `S06`), sta kritični vrzeli še vedno odprti: (a) končni točki `GET/PUT /api/users/{user_id}` ne zahtevata avtentikacije (`S01`, `S02` — v testu je bil profil celo spremenjen v bazi), in (b) `app/core/security.py` ima `verify_signature: False` (`S04`, `S05`), kar omogoča ponarejanje žetona JWT za kateregakoli uporabnika. Zaupnost osebnih podatkov in napredka v trenutni reviziji **ni zagotovljena**.

---

## 6. Priporočila za odpravo neskladij pred naslednjo presojo

1. **Varnost (kritično):** V [backend/app/core/security.py](../backend/app/core/security.py) vklopiti preverjanje podpisa in občinstva JWT (`verify_signature=True` s ključem `SUPABASE_JWT_SECRET` oziroma JWKS); na `GET /api/users/{user_id}` in `PUT /api/users/{user_id}` v [backend/app/api/users.py](../backend/app/api/users.py) dodati `Depends(get_current_user)` ter preverjanje lastništva (`current_user["sub"] == user["auth_user_id"]`).
2. **Vključujočnost (visoko):** V [SearchResultCard.tsx](../frontend/src/features/search/components/SearchResultCard.tsx) kartico spremeniti v semantično dostopen element (npr. `<button type="button">` ali `<Link>` z ustreznim fokusnim obročem ter podporo za `Enter`/`Space`).
3. **Učinkovitost delovanja (srednje/visoko):** Za staging/produkcijo na CX23 uvesti več delovnih procesov Uvicorn (`--workers 2`), predpomnjenje definicij učnih poti v pomnilniku ter ponoviti uradni 20-minutni test z [oceni_cas.py](../tests/quality_assessment/oceni_cas.py) na izolirani staging instanci.

---

## 7. Priložena dokazila meritev

- **Lokalni sklop (`1796738559270655800`):**
  - [funkcionalna-pravilnost.json](../test-results/quality-assessment/1796738559270655800/funkcionalna-pravilnost.json) in [referencni-primeri.json](../test-results/quality-assessment/1796738559270655800/referencni-primeri.json)
  - [varnost-zaupnost.json](../test-results/quality-assessment/1796738559270655800/varnost-zaupnost.json)
  - [tipkovnica.json](../test-results/quality-assessment/1796738559270655800/tipkovnica.json), [iskalni-zadetek-dom.json](../test-results/quality-assessment/1796738559270655800/iskalni-zadetek-dom.json) ter posnetki zaslona [T01-blocker.png](../test-results/quality-assessment/1796738559270655800/T01-blocker.png) in `T02.png`–`T05.png`
  - Dnevnika strežnikov: [backend.log](../test-results/quality-assessment/1796738559270655800/backend.log) in [frontend.log](../test-results/quality-assessment/1796738559270655800/frontend.log)
- **Prilagojeni obremenitveni sklop (`20261208T140419Z`):**
  - [manifest.json](../test-results/quality-locust-local/runs/20261208T140419Z/manifest.json), [profile.json](../test-results/quality-locust-local/runs/20261208T140419Z/profile.json), [summary.json](../test-results/quality-locust-local/runs/20261208T140419Z/summary.json) in [oceni-cas-prilagojeno.json](../test-results/quality-locust-local/oceni-cas-prilagojeno.json)
  - [report.html](../test-results/quality-locust-local/runs/20261208T140419Z/report.html), [locust.html](../test-results/quality-locust-local/runs/20261208T140419Z/locust.html), `locust_stats.csv`, `locust_failures.csv`, [events.jsonl](../test-results/quality-locust-local/runs/20261208T140419Z/events.jsonl) in [run.log](../test-results/quality-locust-local/runs/20261208T140419Z/run.log)
- **Kontekstualna referenca staginga:** [18-porocilo-sistemskega-testiranja.md](18-porocilo-sistemskega-testiranja.md) (zagon `20261102T131105Z`).
