# Navodila za izvedbo presoje kakovosti NIDiKo

Ta mapa vsebuje pripravljene merilne module in profile za prihodnjo izvedbo presoje kakovosti po specifikaciji v [Modelu kakovosti](../../docs/21-model-kakovosti.md). Ukazi so za PowerShell in se izvajajo iz korena repozitorija. Ob dejanski meritvi vedno zabeleži ocenjevano revizijo aplikacije (`git rev-parse HEAD`).

## 1. Lokalni sklop (Funkcionalna pravilnost, Zaupnost in Vključujočnost)

Potrebuješ **Python 3.13**, **Node.js 24**, **Docker** in **Chrome/Chromium**. Ukazi pripravijo namensko virtualno okolje `tests/quality_assessment/.venv`, zgradijo frontend z nastavitvami za lokalni preizkus in zaženejo začasno bazo MongoDB. Vrata `5173`, `8008` in `27143` morajo biti prosta.

```powershell
python -m venv tests/quality_assessment/.venv
$py = (Resolve-Path 'tests/quality_assessment/.venv/Scripts/python.exe').Path
& $py -m pip install -r backend/requirements.txt -r tests/quality_assessment/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Namestitev Python odvisnosti ni uspela.' }

npm.cmd ci --prefix frontend
if ($LASTEXITCODE -ne 0) { throw 'Namestitev frontend odvisnosti ni uspela.' }
$env:VITE_API_BASE_URL = 'http://localhost:8008/api'
$env:VITE_SUPABASE_URL = 'http://localhost:54321'
$env:VITE_SUPABASE_ANON_KEY = 'functional-test-public-placeholder'
npm.cmd run build --prefix frontend
if ($LASTEXITCODE -ne 0) { throw 'Gradnja frontenda ni uspela.' }

$mongo = docker run --detach --rm --publish 127.0.0.1:27143:27017 mongo:7.0
if ($LASTEXITCODE -ne 0) { throw 'Zagon testnega MongoDB ni uspel.' }
try {
    & $py tests/quality_assessment/local_assessment.py
} finally {
    docker stop $mongo
}
```

Če želiš meriti ločeno revizijo (izvoženo z `git archive`), nastavi `$env:NIDIKO_SOURCE` na koren te kopije in zgradi `frontend` znotraj nje. Če Chrome ni na privzeti poti `C:\Program Files\Google\Chrome\Application\chrome.exe`, nastavi `$env:CHROME_PATH` na izvršljivo datoteko brskalnika ali namesti Playwrightov Chromium (`& $py -m playwright install chromium`).

Skripta ustvari mapo `test-results/quality-assessment/<ID-zagona>/` in se zaključi s kodo `0`, če so vsi trije lokalni kriteriji izpolnjeni, sicer s kodo `1`:

- **Funkcionalna pravilnost (`funkcionalna-pravilnost.json`):** 8 primerov (`F01–F08`) glede na `referencni-primeri.json`. Meja: **8/8 (100 %)**.
- **Zaupnost (`varnost-zaupnost.json`):** 6 negativnih API varnostnih scenarijev (`S01–S06`, pričakovan status `401` ali `403`). Meja: **6/6 (100 %)**.
- **Vključujočnost (`tipkovnica.json`):** 5 korakov uporabniškega toka (`T01–T05`) izključno s tipkovnico ter posnetki zaslona PNG. Ob odpovedi `T01` se učno pot odpre neposredno za ločeno preverjanje korakov `T02–T05`, pri čemer `T01` obdrži oceno `FAIL`. Meja: **5/5 (100 %)**.

## 2. Časovno obnašanje pri oddaji vprašalnika (Staging + Locust)

Za izvedbo potrebuješ dostop do izolirane instance staginga z namensko bazo MongoDB (`up_001`, 14 vprašanj), konfiguracijo CX23 z enim procesom Uvicorn, pripravljenim glasovnim predpomnilnikom in nastavljenim premorom CI/CD (`STAGING_DEPLOY_PAUSED=true`). Podrobna priprava okolja in čiščenje podatkov sta opisana v [navodilih za obremenitveno testiranje](../performance/README.md).

V okolje procesa nastavi `PERF_BASE_URL` na osnovni URL izolirane instance, `PERF_DATABASE_NAME` na ime namenske baze in `PERF_MONGODB_URI` na povezavo iz upravljalnika skrivnosti. V spodnjem ukazu zamenjaj domeno zvoka z dejansko dovoljeno domeno.

```powershell
python -m venv tests/performance/.venv
$pyPerf = (Resolve-Path 'tests/performance/.venv/Scripts/python.exe').Path
& $pyPerf -m pip install -r tests/performance/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Namestitev Locusta ni uspela.' }

$audioHost = 'IME-RACUNA.blob.core.windows.net'
$appRevision = (git rev-parse HEAD).Trim()
$runRoot = Join-Path (Get-Location) ("test-results/quality-locust-" + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
$pool = Join-Path $runRoot 'pool.json'
$results = Join-Path $runRoot 'runs'
& $pyPerf tests/performance/scripts/prepare_test_data.py --count 1000 --target-id up_001 --audio-host $audioHost --output $pool --confirm-database $env:PERF_DATABASE_NAME
if ($LASTEXITCODE -ne 0) { throw 'Priprava sintetičnih profilov ni uspela.' }

$runArgs = @(
    '--profile', 'tests/quality_assessment/locust-profil.json',
    '--data', $pool,
    '--base-url', $env:PERF_BASE_URL,
    '--app-commit', $appRevision,
    '--environment-note', 'Izolirani staging, namenska baza, en proces Uvicorn',
    '--output', $results
)
& $pyPerf tests/performance/scripts/run_endurance.py @runArgs
if ($LASTEXITCODE -ne 0) { throw 'Predogled konfiguracije ni uspel.' }
& $pyPerf tests/performance/scripts/run_endurance.py @runArgs --execute

$run = Get-ChildItem -LiteralPath $results -Directory | Select-Object -First 1
if (-not $run) { throw 'Mapa izvedenega zagona manjka.' }
& $pyPerf tests/quality_assessment/oceni_cas.py $run.FullName
```

Profil obsega postopni dvig na 100 aktivnih mest, 5 minut ogrevanja, 20 minut stabilne obremenitve in 2 minuti zaključnega opazovanja. Skripta `oceni_cas.py` iz `manifest.json`, `events.jsonl` in `summary.json` preveri veljavnost zagona ter oceni delež uspešnih oddaj `ordinary/evaluate` v največ 400 ms (meja: **$\ge 99\,\%$**, izhodna koda `0` ob izpolnitvi meje oziroma `1` ob neizpolnitvi).
