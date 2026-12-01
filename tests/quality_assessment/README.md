# Presoja kakovosti NIDiKo

Testi zajemajo funkcionalno pravilnost priporočila, časovno obnašanje pri oddaji vprašalnika in vključujočnost pri uporabi tipkovnice. Izvorna presoja je bila izvedena na reviziji `922ce2f5cf2ec611a1b51563be87a25b45b03feb`. Za ponovno meritev iste revizije nastavi `NIDIKO_SOURCE` na ločeno kopijo te revizije.

## Lokalni preizkus priporočil in tipkovnice

Potrebuješ Python 3.12, Node.js, Docker in Chrome. Ukaze zaženi iz korena repozitorija. Nastavitve gradnje v primeru so za lokalni preizkus.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt playwright==1.65.2
npm.cmd ci --prefix frontend
$env:VITE_API_BASE_URL = 'http://localhost:8008/api'
$env:VITE_SUPABASE_URL = 'http://localhost:54321'
$env:VITE_SUPABASE_ANON_KEY = 'functional-test-public-placeholder'
npm.cmd run build --prefix frontend

docker run --detach --rm --name nidiko-quality-mongo --publish 127.0.0.1:27143:27017 mongo:7.0
try {
    .\.venv\Scripts\python.exe tests/quality_assessment/local_assessment.py
} finally {
    docker stop nidiko-quality-mongo
}
```

Če je nastavljen `NIDIKO_SOURCE`, gradnjo `npm` izvedi v `frontend` te kopije. Preizkus uporablja vrata `5173`, `8008` in `27143`. Pot do Chroma lahko prilagodiš v konstanti `CHROME`. Rezultati se zapišejo v `test-results/quality-assessment/`.

- `funkcionalna-pravilnost.json` vsebuje pet primerov in dejanske vrednosti `start_module_id` ter `start_learning_unit_id`. Meja je 5/5 pravilnih primerov.
- `tipkovnica.json` vsebuje pet korakov, sled fokusa in izide. Meja je 5/5. Če prvi korak odpove, neposredno odprtje učne poti omogoči ločeno merjenje preostalih korakov. Prvi korak obdrži oceno `FAIL`.

## Odzivnost pri oddaji vprašalnika

Uporabi [obstoječi testni sklop Locust](../performance/README.md) z namensko staging instanco in sintetičnimi profili. Poganjalniku `tests/performance/scripts/run_endurance.py` podaj `--profile tests/quality_assessment/locust-profil.json`. Profil predvidi 100 aktivnih mest in 20 minut stabilne obremenitve, poleg ogrevanja in zaključnega opazovanja.

Po končanem zagonu izračunaj dogovorjeni kriterij, pri katerem mora vsaj 99 % vseh oddaj v stabilni fazi prejeti veljaven in uspešen odgovor v največ 400 ms.

```powershell
python tests/quality_assessment/oceni_cas.py POT_DO_MAPE_ZAGONA
```
