# data.gouv.fr answers

Recorded on 2026-11-27 from the public APIs, for *Population des communes du
Finistère* (Conseil départemental du Finistère, Licence Ouverte v2.0), then
trimmed to the fields the connector reads:

- `search.json`: `GET https://www.data.gouv.fr/api/1/datasets/?q=…&page_size=2`
- `dataset.json`: `GET https://www.data.gouv.fr/api/1/datasets/62b25c51ea3141106f538362/`
  (three of its resources: CSV, XLSX, Parquet)
- `profile.json`: `GET https://tabular-api.data.gouv.fr/api/resources/984916d0-18e3-439e-a795-352f10389e4f/profile/`
- `data-page-1.json`: `…/data/?page=1&page_size=3`; `data-page-2.json` is
  made from it (two rows, no next link) to stand for a last page.

Recorded on 2026-12-01, trimmed the same way, for the dataservices search:

- `dataservices.json`: `GET https://www.data.gouv.fr/api/1/dataservices/?q=sirene`,
  two of its answers (*API Sirene – accès ouvert (v4)* of the Insee, and the
  Côtes d'Armor's Sirene extract, which publishes no rate limit or licence)
- `dataservice-datasets.json`: `GET https://www.data.gouv.fr/api/1/datasets/?dataservice=6aec8c3fc9ca1a3495154674`,
  the dataset the Insee API serves (its licence)
