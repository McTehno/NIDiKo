# Ponovitev presoje kakovosti NIDiKo

Izvorna presoja je bila izvedena na reviziji `922ce2f5cf2ec611a1b51563be87a25b45b03feb`. Ukazi so za PowerShell in se izvajajo iz korena repozitorija, ki vsebuje mapo `tests/quality_assessment`. Za primerjavo z izvorno presojo uporabi isto revizijo aplikacije. Za meritev nove različice zapiši njeno revizijo skupaj z rezultati.

## 1. Pravilnost priporočila in uporaba tipkovnice

Potrebuješ Python 3.12, Node.js 24, Docker in Chrome. Naslednji ukazi pripravijo kopijo aplikacije iz izvorne revizije v prezrti mapi `test-results/`. Za vsak ponovni zagon izberejo novo mapo in ustvarijo začasno lokalno bazo. Vrata `5173`, `8008` in `27143` morajo biti prosta.

```powershell
$revision = '922ce2f5cf2ec611a1b51563be87a25b45b03feb'
$localRun = Join-Path (Get-Location) ("test-results/reprodukcija-" + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
New-Item -ItemType Directory -Path $localRun | Out-Null
$archive = Join-Path $localRun 'source.zip'
git archive --format=zip --output=$archive $revision backend/app backend/data backend/tests/functional backend/requirements.txt frontend
if ($LASTEXITCODE -ne 0) { throw 'Izvoz revizije ni uspel.' }
$env:NIDIKO_SOURCE = Join-Path $localRun 'source'
Expand-Archive -LiteralPath $archive -DestinationPath $env:NIDIKO_SOURCE

python -m venv .venv
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
& $py -m pip install -r (Join-Path $env:NIDIKO_SOURCE 'backend/requirements.txt') playwright==1.65.2
if ($LASTEXITCODE -ne 0) { throw 'Namestitev Python odvisnosti ni uspela.' }
$frontend = Join-Path $env:NIDIKO_SOURCE 'frontend'
npm.cmd ci --prefix $frontend
if ($LASTEXITCODE -ne 0) { throw 'Namestitev frontend odvisnosti ni uspela.' }
$env:VITE_API_BASE_URL = 'http://localhost:8008/api'
$env:VITE_SUPABASE_URL = 'http://localhost:54321'
$env:VITE_SUPABASE_ANON_KEY = 'functional-test-public-placeholder'
npm.cmd run build --prefix $frontend
if ($LASTEXITCODE -ne 0) { throw 'Gradnja frontenda ni uspela.' }

$mongo = docker run --detach --rm --publish 127.0.0.1:27143:27017 mongo:7.0
if ($LASTEXITCODE -ne 0) { throw 'Zagon testnega MongoDB ni uspel.' }
try {
    & $py tests/quality_assessment/local_assessment.py
    if ($LASTEXITCODE -ne 0) { throw 'Zagon testov se ni dokončal.' }
} finally {
    docker stop $mongo
}
```

Preizkus uporablja Chrome na poti, določeni v konstanti `CHROME` v `local_assessment.py`. Če želiš meriti delovno kopijo, nastavi `NIDIKO_SOURCE` na njen koren in zgradi frontend v tej kopiji.

Skripta izpiše mapo `test-results/quality-assessment/<ID-zagona>/`. Uspeh posamezne metrike odčitaj iz zapisnikov.

- **Funkcionalna pravilnost.** `referencni-primeri.json` določa pričakovana priporočila, `funkcionalna-pravilnost.json` pa vsebuje dejanski začetni modul in učno enoto za vsak primer. Meja je 5/5. Izvorna izvedba je dosegla 5/5.
- **Vključujočnost.** `tipkovnica.json` vsebuje pet korakov, sled fokusa in izide. Posnetki PNG prikazujejo stanje brskalnika ob posameznih korakih. Meja je 5/5. Izvorna izvedba je dosegla 4/5, saj kartica zadetka v naprednem iskanju ni prejela fokusa. Po neposrednem odprtju učne poti se preostali koraki preverijo ločeno. Prvi korak obdrži oceno `FAIL`.

## 2. Časovno obnašanje pri oddaji vprašalnika

Potrebuješ dostop do izolirane instance staginga, ki uporablja namensko MongoDB s testnimi vsebinami `up_001`. Za primerljivo ponovitev uporabi konfiguracijo CX23 z enim procesom Uvicorn, 14 vprašanj, isti profil prometa ter pripravljeno glasovno pomoč. Izvorni generator Locust je do instance dostopal prek tunela SSH. Zabeleži revizijo, konfiguracijo, stanje predpomnilnika in način dostopa. [Priprava in čiščenje staging okolja](../performance/README.md)

V okolje procesa nastavi `PERF_BASE_URL` na osnovni URL izolirane instance, `PERF_DATABASE_NAME` na ime namenske baze in `PERF_MONGODB_URI` na povezavo, ki jo dobiš iz upravljalnika skrivnosti. V ukazih zamenjaj domeno zvoka z dejansko dovoljeno domeno in uporabi dejanski commit testirane instance.

```powershell
python -m venv tests/performance/.venv
$pyPerf = (Resolve-Path 'tests/performance/.venv/Scripts/python.exe').Path
& $pyPerf -m pip install -r tests/performance/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Namestitev Locusta ni uspela.' }

$audioHost = 'IME-RACUNA.blob.core.windows.net'
$appRevision = '922ce2f5cf2ec611a1b51563be87a25b45b03feb'
$runRoot = Join-Path (Get-Location) ("test-results/quality-locust-" + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
$pool = Join-Path $runRoot 'pool.json'
$results = Join-Path $runRoot 'runs'
& $pyPerf tests/performance/scripts/prepare_test_data.py --count 600 --target-id up_001 --audio-host $audioHost --output $pool --confirm-database $env:PERF_DATABASE_NAME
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

Profil obsega postopni dvig na 100 aktivnih mest, pet minut ogrevanja, 20 minut stabilne obremenitve in dve minuti zaključnega opazovanja. `oceni_cas.py` iz datotek `manifest.json`, `events.jsonl` in `summary.json` preveri veljavnost zagona in oceni oddaje v stabilni fazi. Izhodna koda `1` ob izpisani oceni `izpolnjeno: false` pomeni, da veljavna meritev ni dosegla meje. Izvorni rezultat je bil 208 od 329 oddaj v največ 400 ms oziroma 63,22 % ob meji 99 %.
