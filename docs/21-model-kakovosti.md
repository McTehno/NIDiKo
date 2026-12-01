# Model kakovosti aplikacije NIDiKo

## Namen in obseg

NIDiKo je spletna aplikacija za usmerjanje uporabnikov pri razvoju digitalnih kompetenc. Presoja se osredotoča na glavni uporabniški tok, v katerem uporabnik poišče učno pot, opravi samooceno in dobi priporočilo za nadaljevanje učenja. Ocenjevana revizija aplikacije je `922ce2f`.

Model kakovosti temelji na ISO/IEC 25010:2023, izvedba presoje pa na okviru ISO/IEC 25040:2024. Za NIDiKo so izbrane tri karakteristike in po ena podkarakteristika za vsako. Izbor zajema pravilnost priporočila, odzivnost ob oddaji vprašalnika in možnost izvedbe ključnega toka samo s tipkovnico.

## Izbrane karakteristike in merila

| Karakteristika | Podkarakteristika | Zahteva za NIDiKo | Metrika | Meja za uspeh |
| --- | --- | --- | --- | --- |
| **Funkcionalna primernost** (*Functional Suitability*) | Funkcionalna pravilnost (*Functional Correctness*) | Vprašalnik na podlagi odgovorov in strukture učne poti določi pričakovani začetni modul oziroma učno enoto. | Delež testnih primerov, v katerih se vrnjeno priporočilo ujema z vnaprej določenim pričakovanim rezultatom. | **100 %** v dogovorjenem naboru testnih primerov. |
| **Učinkovitost delovanja** (*Performance Efficiency*) | Časovno obnašanje (*Time Behaviour*) | Aplikacija pri ciljni sočasni obremenitvi pravočasno obdela oddajo vprašalnika. | Delež vseh oddaj, ki pri 100 aktivnih mestih prejmejo veljaven in uspešen odgovor API v največ 400 ms. | **Najmanj 99 %** vseh oddaj. |
| **Zmožnost interakcije** (*Interaction Capability*) | Vključujočnost (*Inclusivity*) | Uporabnik lahko ključne korake od iskanja učne poti do dostopa do priporočila izvede samo s tipkovnico. | Delež petih ključnih korakov, izvedljivih samo s tipkovnico. | **5 od 5 korakov**. |

## Utemeljitev kriterijev

- **Funkcionalna pravilnost.** Pravilnost priporočila je osrednja zahteva, saj določa uporabnikov naslednji učni korak. Pričakovani rezultati izhajajo iz dokumentiranih pravil vprašalnika za zaporedne in vzporedne vsebine. Meja zahteva pravilno priporočilo v vsakem dogovorjenem primeru. [Logika vprašalnika](14-logika-vprasalnika.md)
- **Časovno obnašanje.** Uporabnik po oddaji čaka na rezultat, od katerega je odvisen njegov naslednji korak. Meja 400 ms za najmanj 99 % oddaj in obremenitev 100 aktivnih mest izhajata iz projektnega načrta vzdržljivostnega testiranja. [Načrt vzdržljivostnega testiranja](17-nacrt-sistemskega-testiranja.md)
- **Vključujočnost.** Preverjanje zajema iskanje in odprtje učne poti, odprtje vprašalnika, izbiro odgovorov in napredovanje, oddajo ter dostop do priporočila. Zahteva po uspehu vseh petih korakov izhaja iz tega, da lahko že ena ovira prepreči dokončanje toka. Podlaga za preverjanje upravljanja s tipkovnico je kriterij 2.1.1 standarda WCAG 2.2. [W3C WCAG 2.2 – Keyboard](https://www.w3.org/TR/WCAG22/#keyboard)

## Izvedba presoje

### Ponovitev testov

1. Za funkcionalno pravilnost in vključujočnost pripravi lokalno kopijo ocenjevane revizije, začasno bazo MongoDB in Chrome. Zaženi `tests/quality_assessment/local_assessment.py` in v mapi `test-results/quality-assessment/` poišči zapisnika `funkcionalna-pravilnost.json` ter `tipkovnica.json`.
2. Za časovno obnašanje uporabi namensko staging instanco in zaženi Locust s profilom `tests/quality_assessment/locust-profil.json`. Po zaključenem zagonu uporabi `tests/quality_assessment/oceni_cas.py` za izračun deleža pravočasnih oddaj.

Celotni ukazi PowerShell, zahtevane nastavitve in izvorni rezultati za primerjavo so v [navodilih za ponovitev presoje](../tests/quality_assessment/README.md).

## Standardi in referenčni viri

- [ISO/IEC 25010:2023 – model kakovosti produkta](https://www.iso.org/standard/78176.html)
- [ISO/IEC 25040:2024 – okvir presoje kakovosti](https://www.iso.org/standard/83467.html)
- [ISO25000.com – pregled karakteristik in podkarakteristik ISO/IEC 25010](https://iso25000.com/en/iso-25000-standards/iso-25010)
