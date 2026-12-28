# Changelog

## [0.19.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.19.0...v0.19.1) (2026-12-28)


### Chores

* **deps:** update all non-major ([b8e6937](https://github.com/KevinDeBenedetti/dataset-generator/commit/b8e6937067dfdd7b4cc2e5f2d37ee87c03ee86fe))
* **deps:** update hadolint ([852317a](https://github.com/KevinDeBenedetti/dataset-generator/commit/852317a86dd9b8c6c90562f625d3361d2f44fe53))
* **deps:** update hadolint ([c2dc52b](https://github.com/KevinDeBenedetti/dataset-generator/commit/c2dc52b2ed200bec459f2651cd41a3c96da69f58))
* **deps:** update kevindebenedetti/github-workflows action to v0.61.1 ([90b3e07](https://github.com/KevinDeBenedetti/dataset-generator/commit/90b3e078520db962e9633030f45ef1e97b633182))
* **make:** add make nuke and keep the data in make clean ([a3a4cb1](https://github.com/KevinDeBenedetti/dataset-generator/commit/a3a4cb1572d34ad2b9288be1ebdf52725efaba51))
* use AGENTS.md as the only project instruction file ([0ab87e4](https://github.com/KevinDeBenedetti/dataset-generator/commit/0ab87e4d1859022a48c7591da40199ead559bc2e))

## [0.19.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.18.2...v0.19.0) (2026-12-15)


### ⚠ BREAKING CHANGES

* the API and the worker refuse to start when DRAFT_STORE_URL cannot be written: mount a writable volume at /data/drafts (make dev-local: DRAFT_STORE_URL=file://$PWD/data/drafts make dev-local).
* the /resumes routes and the resume-qa job are removed; REACTIVE_RESUME_URL and REACTIVE_RESUME_API_KEY are no longer read.

### Features

* check the draft store at start-up and document upgrades ([c06ef8b](https://github.com/KevinDeBenedetti/dataset-generator/commit/c06ef8bef8f823782e1356ba2f139d8ed2db25be)), closes [#406](https://github.com/KevinDeBenedetti/dataset-generator/issues/406) [#407](https://github.com/KevinDeBenedetti/dataset-generator/issues/407) [#408](https://github.com/KevinDeBenedetti/dataset-generator/issues/408) [#409](https://github.com/KevinDeBenedetti/dataset-generator/issues/409) [#410](https://github.com/KevinDeBenedetti/dataset-generator/issues/410)
* remove the Resume page and Reactive Resume ([95ca6fd](https://github.com/KevinDeBenedetti/dataset-generator/commit/95ca6fd89398b8e60826824d333bb4855286c5c7))


### Bug Fixes

* **deps:** override semver to 7.8.6 for GHSA-rfgr-cjwv-66j6 ([89004e8](https://github.com/KevinDeBenedetti/dataset-generator/commit/89004e8030a1c177b809bcc580e276837dce2d27))


### Chores

* **deps:** keep dev dependency ranges and move the next patch to 16.5.0 ([666a255](https://github.com/KevinDeBenedetti/dataset-generator/commit/666a255c2d79526c1cafcb927ab801e5c8cdd26b)), closes [#403](https://github.com/KevinDeBenedetti/dataset-generator/issues/403)
* **deps:** update all non-major ([ce81899](https://github.com/KevinDeBenedetti/dataset-generator/commit/ce81899b8dacba5dc7f11098e731ed14370da1c5))
* **deps:** update ghcr.io/astral-sh/uv docker tag to v0.13.15 ([889bde7](https://github.com/KevinDeBenedetti/dataset-generator/commit/889bde7b86b869714a1efbff6b7a1702270f5ad8))
* **deps:** update ghcr.io/hadolint/hadolint docker tag to v2.16.1 ([bac5439](https://github.com/KevinDeBenedetti/dataset-generator/commit/bac54395045b9273f078aef807c58528c9f0f36b))
* **deps:** update kevindebenedetti/github-workflows action to v0.58.1 ([fda9bda](https://github.com/KevinDeBenedetti/dataset-generator/commit/fda9bda39aad651daded25af78c81643236ad117))

## [0.18.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.18.1...v0.18.2) (2026-12-07)


### Chores

* **deps:** lock file maintenance ([3fdbcba](https://github.com/KevinDeBenedetti/dataset-generator/commit/3fdbcba0b93aedb61214592961719c5ffdfa2735))

## [0.18.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.18.0...v0.18.1) (2026-12-04)


### Bug Fixes

* audit fixes across sources, recipes, review, auth and CI ([72d552d](https://github.com/KevinDeBenedetti/dataset-generator/commit/72d552d4437b18053dcf27efb7c40ae2b9276290)), closes [#354](https://github.com/KevinDeBenedetti/dataset-generator/issues/354) [#355](https://github.com/KevinDeBenedetti/dataset-generator/issues/355) [#356](https://github.com/KevinDeBenedetti/dataset-generator/issues/356) [#360](https://github.com/KevinDeBenedetti/dataset-generator/issues/360) [#361](https://github.com/KevinDeBenedetti/dataset-generator/issues/361) [#362](https://github.com/KevinDeBenedetti/dataset-generator/issues/362) [#363](https://github.com/KevinDeBenedetti/dataset-generator/issues/363) [#364](https://github.com/KevinDeBenedetti/dataset-generator/issues/364) [#365](https://github.com/KevinDeBenedetti/dataset-generator/issues/365) [#366](https://github.com/KevinDeBenedetti/dataset-generator/issues/366) [#367](https://github.com/KevinDeBenedetti/dataset-generator/issues/367) [#368](https://github.com/KevinDeBenedetti/dataset-generator/issues/368) [#369](https://github.com/KevinDeBenedetti/dataset-generator/issues/369) [#370](https://github.com/KevinDeBenedetti/dataset-generator/issues/370) [#371](https://github.com/KevinDeBenedetti/dataset-generator/issues/371) [#372](https://github.com/KevinDeBenedetti/dataset-generator/issues/372) [#373](https://github.com/KevinDeBenedetti/dataset-generator/issues/373) [#375](https://github.com/KevinDeBenedetti/dataset-generator/issues/375) [#378](https://github.com/KevinDeBenedetti/dataset-generator/issues/378) [#381](https://github.com/KevinDeBenedetti/dataset-generator/issues/381) [#382](https://github.com/KevinDeBenedetti/dataset-generator/issues/382) [#383](https://github.com/KevinDeBenedetti/dataset-generator/issues/383) [#384](https://github.com/KevinDeBenedetti/dataset-generator/issues/384) [#385](https://github.com/KevinDeBenedetti/dataset-generator/issues/385) [#386](https://github.com/KevinDeBenedetti/dataset-generator/issues/386) [#387](https://github.com/KevinDeBenedetti/dataset-generator/issues/387) [#388](https://github.com/KevinDeBenedetti/dataset-generator/issues/388)

## [0.18.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.17.3...v0.18.0) (2026-12-02)


### ⚠ BREAKING CHANGES

* the /github and /recipes routes and the github-personal, github-recipe and knowledge-corpus jobs are removed; CORPUS_REINDEX_*, GITHUB_USERNAME, GITHUB_TOKEN and HF_QA_DATASET_* are no longer read.
* **auth:** POST /auth/hf and the Infomaniak provider are removed; set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET instead of INFOMANIAK_*.
* outside development the server refuses to start without ADMIN_USERNAME and ADMIN_PASSWORD_HASH (python -m server.cli hash-password) and a file:/// DRAFT_STORE_URL; the promote-admin command is removed.

### Features

* **auth:** sign in with Google or GitHub, never with a Hugging Face token ([2b6e121](https://github.com/KevinDeBenedetti/dataset-generator/commit/2b6e121f6fbacb3ac787b40d562f5d686ef48de5)), closes [#348](https://github.com/KevinDeBenedetti/dataset-generator/issues/348)
* build Hub datasets from open data with data sources, recipes and review ([61971a1](https://github.com/KevinDeBenedetti/dataset-generator/commit/61971a1ec1e11a36d4a75f77d7000772b2e08055)), closes [#297](https://github.com/KevinDeBenedetti/dataset-generator/issues/297) [#298](https://github.com/KevinDeBenedetti/dataset-generator/issues/298) [#299](https://github.com/KevinDeBenedetti/dataset-generator/issues/299) [#300](https://github.com/KevinDeBenedetti/dataset-generator/issues/300) [#301](https://github.com/KevinDeBenedetti/dataset-generator/issues/301) [#303](https://github.com/KevinDeBenedetti/dataset-generator/issues/303) [#304](https://github.com/KevinDeBenedetti/dataset-generator/issues/304) [#305](https://github.com/KevinDeBenedetti/dataset-generator/issues/305) [#306](https://github.com/KevinDeBenedetti/dataset-generator/issues/306) [#307](https://github.com/KevinDeBenedetti/dataset-generator/issues/307) [#308](https://github.com/KevinDeBenedetti/dataset-generator/issues/308) [#309](https://github.com/KevinDeBenedetti/dataset-generator/issues/309) [#310](https://github.com/KevinDeBenedetti/dataset-generator/issues/310) [#311](https://github.com/KevinDeBenedetti/dataset-generator/issues/311) [#312](https://github.com/KevinDeBenedetti/dataset-generator/issues/312) [#313](https://github.com/KevinDeBenedetti/dataset-generator/issues/313) [#314](https://github.com/KevinDeBenedetti/dataset-generator/issues/314) [#315](https://github.com/KevinDeBenedetti/dataset-generator/issues/315) [#316](https://github.com/KevinDeBenedetti/dataset-generator/issues/316) [#317](https://github.com/KevinDeBenedetti/dataset-generator/issues/317) [#319](https://github.com/KevinDeBenedetti/dataset-generator/issues/319) [#320](https://github.com/KevinDeBenedetti/dataset-generator/issues/320) [#322](https://github.com/KevinDeBenedetti/dataset-generator/issues/322)
* **corpus:** publish complete, versioned snapshots with content hashes ([f3eb003](https://github.com/KevinDeBenedetti/dataset-generator/commit/f3eb00300063cad1407ca5de1bdf100d7177076d))
* remove the GitHub data features ([dee1fe9](https://github.com/KevinDeBenedetti/dataset-generator/commit/dee1fe9d8bd634bd7a580e51d2141f8216a928be))
* **sources:** offer only the upload, data.gouv.fr and REST connectors ([76ef756](https://github.com/KevinDeBenedetti/dataset-generator/commit/76ef756b7dfba987d67e45801f1ce05ab6b9741c))
* stream SQL dumps, list data.gouv.fr APIs, translate presets, skip missing mask columns ([0b9472b](https://github.com/KevinDeBenedetti/dataset-generator/commit/0b9472b3f4c565b0987cfde8a1d9e08344a112ff)), closes [#340](https://github.com/KevinDeBenedetti/dataset-generator/issues/340) [#341](https://github.com/KevinDeBenedetti/dataset-generator/issues/341) [#342](https://github.com/KevinDeBenedetti/dataset-generator/issues/342) [#343](https://github.com/KevinDeBenedetti/dataset-generator/issues/343) [#344](https://github.com/KevinDeBenedetti/dataset-generator/issues/344) [#347](https://github.com/KevinDeBenedetti/dataset-generator/issues/347)


### Bug Fixes

* **corpus:** keep nested READMEs, refuse splits cut with other chunker settings, label cards above 1M ([5e8890b](https://github.com/KevinDeBenedetti/dataset-generator/commit/5e8890b37eb8544dbc3e7167141137bbf5674b85))
* **deps:** override cross-spawn to 7.1.2 for GHSA-ghv9-86vm-4v8m ([58ecfdf](https://github.com/KevinDeBenedetti/dataset-generator/commit/58ecfdff2b51b74b4f95b2d20e3a5dc1b324074b))
* **migrations:** read the sign-up policy as the JSON column returns it ([469aff9](https://github.com/KevinDeBenedetti/dataset-generator/commit/469aff96befdb1aba5dccb3623e681996095921f))
* restore the local stack ports in .env.example ([7d789a6](https://github.com/KevinDeBenedetti/dataset-generator/commit/7d789a6301447f5ef1de897d5f61e5834b7587eb))
* **tests:** commit the data source fixtures the data/ ignore rule hid ([92fa702](https://github.com/KevinDeBenedetti/dataset-generator/commit/92fa702227348ad035fbdd88c747019c842f744a))
* **web:** quote the literal braces of the REST config hint ([1d7313b](https://github.com/KevinDeBenedetti/dataset-generator/commit/1d7313bda17282211bd7eb0cb2d82b9db6ee6399))


### Chores

* **deps:** lock file maintenance ([d71ebe4](https://github.com/KevinDeBenedetti/dataset-generator/commit/d71ebe416f0ce8ad603f303078f7b20ea27f22c9))
* drop the stale GitHub, corpus and Infomaniak comments from .env.example ([aa4744d](https://github.com/KevinDeBenedetti/dataset-generator/commit/aa4744d6a99c00d27f1faf8263a5ed90b4a6c6b3))
* **web:** set the quality page state without effects ([1d3ff0d](https://github.com/KevinDeBenedetti/dataset-generator/commit/1d3ff0dc31dd82cf39a943074738846d8579ee60))

## [0.17.3](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.17.2...v0.17.3) (2026-11-24)


### Bug Fixes

* **images:** clear the release scan findings ([b9834e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b9834e6b4233ae250fb26113b214a82041742dc3))

## [0.17.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.17.1...v0.17.2) (2026-11-24)


### Chores

* **main:** release 0.17.1 ([05745a8](https://github.com/KevinDeBenedetti/dataset-generator/commit/05745a890f0efcbc5d3be670f07b126486e106cb))

## [0.17.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.17.0...v0.17.1) (2026-11-24)


### Bug Fixes

* address the 2026-11 audit issues ([7cc19e7](https://github.com/KevinDeBenedetti/dataset-generator/commit/7cc19e7339d456ee2522d60b0bf5995ab410eaf6)), closes [#253](https://github.com/KevinDeBenedetti/dataset-generator/issues/253) [#254](https://github.com/KevinDeBenedetti/dataset-generator/issues/254) [#255](https://github.com/KevinDeBenedetti/dataset-generator/issues/255) [#256](https://github.com/KevinDeBenedetti/dataset-generator/issues/256) [#257](https://github.com/KevinDeBenedetti/dataset-generator/issues/257) [#258](https://github.com/KevinDeBenedetti/dataset-generator/issues/258) [#259](https://github.com/KevinDeBenedetti/dataset-generator/issues/259) [#260](https://github.com/KevinDeBenedetti/dataset-generator/issues/260) [#261](https://github.com/KevinDeBenedetti/dataset-generator/issues/261) [#262](https://github.com/KevinDeBenedetti/dataset-generator/issues/262) [#263](https://github.com/KevinDeBenedetti/dataset-generator/issues/263) [#264](https://github.com/KevinDeBenedetti/dataset-generator/issues/264) [#265](https://github.com/KevinDeBenedetti/dataset-generator/issues/265) [#266](https://github.com/KevinDeBenedetti/dataset-generator/issues/266) [#267](https://github.com/KevinDeBenedetti/dataset-generator/issues/267) [#268](https://github.com/KevinDeBenedetti/dataset-generator/issues/268)

## [0.17.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.16.0...v0.17.0) (2026-11-23)


### Features

* **collections:** implement deployment ID management for Qdrant collections ([b0b35e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0b35e6b4b23c8262f86ae265d7cc7187baf2353))
* **http:** migrate from httpx to httpx2 for improved transport handling ([5a320c4](https://github.com/KevinDeBenedetti/dataset-generator/commit/5a320c410e48bc9051ae0ee86470e53b9615706a))
* **i18n:** add English and French for the web app and the server ([5878db4](https://github.com/KevinDeBenedetti/dataset-generator/commit/5878db434174011c9caa7e96e184385fd80bf68d))
* **resumes:** add skipped reason to ResumeDatasetOut schema ([b0b35e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0b35e6b4b23c8262f86ae265d7cc7187baf2353))
* **schedules:** enhance scheduling logic with skipped reasons and retry mechanism ([b0b35e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0b35e6b4b23c8262f86ae265d7cc7187baf2353))
* **similarity:** create a new service for checking near-duplicate pairs ([b0b35e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0b35e6b4b23c8262f86ae265d7cc7187baf2353))


### Bug Fixes

* **i18n:** address the review of the multilingual branch ([19e933d](https://github.com/KevinDeBenedetti/dataset-generator/commit/19e933d52fa2578d89d2647906808ab24239df88))
* **i18n:** open only our own language catalogs, and give the session test a real owner ([8ef4a00](https://github.com/KevinDeBenedetti/dataset-generator/commit/8ef4a00261c39f3fecf7aa7cd43214b06e3a9d4b))


### Chores

* **datasets:** replace internal similarity check with shared service ([b0b35e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0b35e6b4b23c8262f86ae265d7cc7187baf2353))

## [0.16.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.15.2...v0.16.0) (2026-11-17)


### Features

* **jobs:** refactor resume QA job and introduce incremental Q&A build ([4c4cbbb](https://github.com/KevinDeBenedetti/dataset-generator/commit/4c4cbbb3fdfc11f722213148c6b5f6a04db7b4f5))
* **tests:** add comprehensive tests for hub_repo functionality ([ddd6bc1](https://github.com/KevinDeBenedetti/dataset-generator/commit/ddd6bc1df23c81cc6ecc9e4bff741bdb2e07cccc))
* **tests:** add tests for dataset processing and error handling ([ca68c26](https://github.com/KevinDeBenedetti/dataset-generator/commit/ca68c26dd803c66a7f1938f7215134a0548721d7))

## [0.15.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.15.1...v0.15.2) (2026-11-15)


### Chores

* update dependencies for improved performance ([2cd0ecb](https://github.com/KevinDeBenedetti/dataset-generator/commit/2cd0ecb2a8377a0b1eecf46baac4bcca40485b3f))

## [0.15.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.15.0...v0.15.1) (2026-11-13)


### Chores

* **docker:** remove unnecessary package managers from images ([3d9367a](https://github.com/KevinDeBenedetti/dataset-generator/commit/3d9367a2604bacd7c8acba778b339e0f8a3296f8))

## [0.15.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.14.0...v0.15.0) (2026-11-12)


### ⚠ BREAKING CHANGES

* the two scheduled dataset-sync workflows are removed, so the Hub is no longer refreshed on a cron. Operators must generate datasets from the GitHub page or the Jobs page. `OPENAI_EMBEDDING_MODEL` now defaults to empty, so vector collections embed locally unless it is set.

### Features

* add GitHub workflow for automatic PR description updates ([7e0f4df](https://github.com/KevinDeBenedetti/dataset-generator/commit/7e0f4dfa8ec8e14bf63d17b607b7d359fe83a390))
* make Hugging Face the source of truth for datasets ([85b38a4](https://github.com/KevinDeBenedetti/dataset-generator/commit/85b38a462a3468e8c2aab4f3ce17c8d1803b9963))
* **next:** add landing menu component and patch next version ([0dbd88e](https://github.com/KevinDeBenedetti/dataset-generator/commit/0dbd88e41b69b7cd5da44b83fd13708f3b0068a6))


### Bug Fixes

* add unit tests for calibration, draft quality, job handling, and schedules ([56f4fdf](https://github.com/KevinDeBenedetti/dataset-generator/commit/56f4fdfd7220582df825a46d1cced360dff45ad7))


### Chores

* **deps:** bump the weekly-all group across 1 directory with 9 updates ([b677240](https://github.com/KevinDeBenedetti/dataset-generator/commit/b677240faeeb9cbb796c9b011574f58e74e72e54))
* remove redundant code blocks from changes section ([c701f5b](https://github.com/KevinDeBenedetti/dataset-generator/commit/c701f5b3be932651dbc25acb0e968d03c916a562))

## [0.14.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.13.1...v0.14.0) (2026-10-31)


### ⚠ BREAKING CHANGES

* outside development, sign-up is now closed by default: a first SSO sign-in no longer creates an account until an admin opens sign-up in the backoffice Platform tab (allow_signup).

### docs

* flag the security review's sign-up change as breaking ([1a5ef7c](https://github.com/KevinDeBenedetti/dataset-generator/commit/1a5ef7cb604bfac0e57a9206fc4b71788c17234e))


### Bug Fixes

* **deps:** upgrade joserfc to 1.7.7 (GHSA-9pg5-8c7x-5hfx) ([0b7342a](https://github.com/KevinDeBenedetti/dataset-generator/commit/0b7342a742cafc5cb0604867046351e46be53215))
* **jobs:** never leave a run stuck in publishing after a cancelled request ([da99aed](https://github.com/KevinDeBenedetti/dataset-generator/commit/da99aed937c19f4286515c73a38c3595b79a4b27))
* **next:** refuse dot-segment open redirects after login ([c72616d](https://github.com/KevinDeBenedetti/dataset-generator/commit/c72616d59903feaa95a581a59dfb006f996df638))
* remove redundant code blocks from changes section ([e72a392](https://github.com/KevinDeBenedetti/dataset-generator/commit/e72a392122e7d3accb4a4f6836fdd0f7541fa3e4))
* **server:** cap a rendered page at about 4 megapixels ([df3e3c8](https://github.com/KevinDeBenedetti/dataset-generator/commit/df3e3c806306305d1e815da60da49b9bda63831e))
* **server:** let the front-end read oversized-body refusals ([62ace0f](https://github.com/KevinDeBenedetti/dataset-generator/commit/62ace0f9005445149f3c8c4e96871c6f1b6bfee7))
* **server:** render uploaded PDFs on a single thread ([08c9f3c](https://github.com/KevinDeBenedetti/dataset-generator/commit/08c9f3c22ee68d21dfc76259d47a5ba44914d1d5))


### Chores

* rename the project to dataset-generator ([8d020f9](https://github.com/KevinDeBenedetti/dataset-generator/commit/8d020f940ced84bd4967c52da778288bf4beb89b))

## [0.13.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.13.0...v0.13.1) (2026-10-25)


### Chores

* **deps:** bump openai ([9d2ea6a](https://github.com/KevinDeBenedetti/dataset-generator/commit/9d2ea6af04b6570b3db19b9fbd875ce8a52902bb))
* **deps:** bump the weekly-all group across 1 directory with 15 updates ([746a9d7](https://github.com/KevinDeBenedetti/dataset-generator/commit/746a9d76b0fedb0092012e5f206d3fa7c3652f1e))

## [0.13.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.12.0...v0.13.0) (2026-10-11)


### ⚠ BREAKING CHANGES

* unify dependency management and update versions

### deps

* unify dependency management and update versions ([ea9d76f](https://github.com/KevinDeBenedetti/dataset-generator/commit/ea9d76fa1c5c3d64435e33e2080ab41fce149008))


### Features

* **jobs:** add deterministic repo metadata pairs and cap docs per repo ([9c7316e](https://github.com/KevinDeBenedetti/dataset-generator/commit/9c7316e49090ffa985de278b98dc1a508641fe36))


### Chores

* **deps:** add Dependabot ignore rule for huggingface-hub 2.x ([4101d21](https://github.com/KevinDeBenedetti/dataset-generator/commit/4101d210305ea857aa93af2ec5c456109b52327a))
* **deps:** upgrade Python and Next.js dependencies and add lockfile sync targets ([985e610](https://github.com/KevinDeBenedetti/dataset-generator/commit/985e61055321c4b7a01349b7c32ba0e7c3290a94))

## [0.12.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.11.0...v0.12.0) (2026-10-07)


### Features

* **server:** introduce tech stack analysis and clean GitHub READMEs ([03994ec](https://github.com/KevinDeBenedetti/dataset-generator/commit/03994ecb30138926dfe4ca270dabe9cc3c1c3340))

## [0.11.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.10.2...v0.11.0) (2026-10-04)


### Features

* **deploy:** add CI workflow for building and publishing production Docker images ([a5d032a](https://github.com/KevinDeBenedetti/dataset-generator/commit/a5d032abb470bb2e17ba715e543215511130ff39))

## [0.10.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.10.1...v0.10.2) (2026-10-04)


### Chores

* **next:** refactor state management and update lockfiles ([05baa98](https://github.com/KevinDeBenedetti/dataset-generator/commit/05baa98fb7000d3019981c3e2b4a4b271462e071))

## [0.10.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.10.0...v0.10.1) (2026-10-04)


### Chores

* **core, env:** harden production defaults and refactor configuration ([8878aab](https://github.com/KevinDeBenedetti/dataset-generator/commit/8878aabac9870a1c361a126c8a3770f6c8354380))
* **next:** remove unused dependencies and navigation menu component ([d303541](https://github.com/KevinDeBenedetti/dataset-generator/commit/d30354135e876210873d93377dc92db9e4689596))

## [0.10.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.9.0...v0.10.0) (2026-10-01)


### ⚠ BREAKING CHANGES

* **api:** add LLM-based Q&A scoring for datasets

### Features

* **admin:** introduce multi-user admin platform with audit, platform settings, and user management ([f8175b1](https://github.com/KevinDeBenedetti/dataset-generator/commit/f8175b1193ee4942211dd94bbddf5fa8f2bf92cd))
* **api,web:** integrate Hugging Face datasets hub and enhance dashboard ([32e4c2e](https://github.com/KevinDeBenedetti/dataset-generator/commit/32e4c2e09911eb9fd8a9ca9be0e7025c80ea722c))
* **api:** add LLM-based Q&A scoring for datasets ([bfcddf8](https://github.com/KevinDeBenedetti/dataset-generator/commit/bfcddf897c69d94528c3377c64b9d3c8a94dc230))
* **api:** add support for fetching HuggingFace datasets ([73e267f](https://github.com/KevinDeBenedetti/dataset-generator/commit/73e267f28f5211c32c2715499f18b3cd772c8fbd))
* **jobs:** introduce corpus and QA dataset sync pipelines ([eebe7a8](https://github.com/KevinDeBenedetti/dataset-generator/commit/eebe7a8ac69121bb88597850bcad539c156e2795))
* **jobs:** qualify bare Hugging Face repo IDs before committing ([9f6f344](https://github.com/KevinDeBenedetti/dataset-generator/commit/9f6f3447958ee75ed2de3cbfc5e91dba41a4a004))
* **server,workflow:** add semantic deduplication, answer grounding, and multi-provider support ([b64adda](https://github.com/KevinDeBenedetti/dataset-generator/commit/b64adda75eddc797147eaceee18303f6ae761d5d))


### Bug Fixes

* remove dead config and fix data-loss/auth/config regressions from the audit ([803a1a9](https://github.com/KevinDeBenedetti/dataset-generator/commit/803a1a9443928bad05bce48992fb02372d5f1718))
* **tests:** harden migration tests against hanging and improve config handling ([0226463](https://github.com/KevinDeBenedetti/dataset-generator/commit/0226463687ae2bd478942d81845b41adf9b65954))
* **tests:** prevent test suite hangs caused by unclosed database sessions ([e630e06](https://github.com/KevinDeBenedetti/dataset-generator/commit/e630e062036b2d060b7bea6f68cdf4d820fa6fee))


### Chores

* add allowlist for server test fake keys and canary tokens ([2a1c872](https://github.com/KevinDeBenedetti/dataset-generator/commit/2a1c8721a1431da69e59bda3a0d4d04493ea4277))
* **api:** migrate API contract workflow from client code to schema dump ([d242de4](https://github.com/KevinDeBenedetti/dataset-generator/commit/d242de4c354203876d64a9cb8f5303ea81ecbbb3))

## [0.9.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.8.0...v0.9.0) (2026-09-25)


### ⚠ BREAKING CHANGES

* Update TODO.md to correct language and clarify deployment scope
* cap openai version and pin ruff lint rules
* cleanup TODO and remove unused API client barrel
* Add OpenAPI schema sync workflow and CORS configuration
* **server, docs:** The login process now issues two cookies (access_token and refresh_token). Existing refresh tokens are invalid after rotation.

### docs

* Update TODO.md to correct language and clarify deployment scope ([e52e115](https://github.com/KevinDeBenedetti/dataset-generator/commit/e52e115e7b9026576c2ab4f04210636e0d767056))


### deps

* cap openai version and pin ruff lint rules ([ed7fb91](https://github.com/KevinDeBenedetti/dataset-generator/commit/ed7fb91eb7cba1e141a953ef8704007e683e05e0))


### Features

* add authentication, Langfuse dataset listing, and app shell ([648f5a6](https://github.com/KevinDeBenedetti/dataset-generator/commit/648f5a602ccb7503268e5b341eea77671b3d1061))
* add google adk & delete litellm ([a614830](https://github.com/KevinDeBenedetti/dataset-generator/commit/a6148303fb10301aba238ada56575ea4d47f1bcf))
* **api:** migrate dataset storage from Langfuse to PostgreSQL and add Hugging Face export ([4b59f78](https://github.com/KevinDeBenedetti/dataset-generator/commit/4b59f78dc622042ac2220b4300da8d2d60a6816d))
* **apps/next, apps/server:** add new endpoints for dataset generation and update documentation ([92b391a](https://github.com/KevinDeBenedetti/dataset-generator/commit/92b391a1e5ae6fca61b212059ea123774bf467fe))
* **apps/next:** add collection search functionality ([d48fe54](https://github.com/KevinDeBenedetti/dataset-generator/commit/d48fe54a6e79a0258db757746815a8e641fd2868))
* dashboard, live crawl SSE, langfuse versioning & dataset stats ([97af48c](https://github.com/KevinDeBenedetti/dataset-generator/commit/97af48c3435f9849674b0b5ec77b1b69a3a193ac))
* langfuse & layout & fixes ([0db7ceb](https://github.com/KevinDeBenedetti/dataset-generator/commit/0db7ceb19bf49b6f6003d415b2947331d8b3032d))
* **logs:** add DEBUG_LOGS dev log console ([37e8c2b](https://github.com/KevinDeBenedetti/dataset-generator/commit/37e8c2bca0e59a0ddc0ced003db115909ae6c7c8))
* **README.md, TODO.md:** document and update dependencies ([4111ce8](https://github.com/KevinDeBenedetti/dataset-generator/commit/4111ce8fa9218e1db790ff40504da4db4f885018))
* **server, docs:** add refresh token support and update auth documentation ([2e834a7](https://github.com/KevinDeBenedetti/dataset-generator/commit/2e834a7b01921a1f877d6b8020b2ec000d5924b8))


### Bug Fixes

* **api:** remove unnecessary whitespace and simplify code ([438730a](https://github.com/KevinDeBenedetti/dataset-generator/commit/438730a2400926393450ba81e7579cb9ba4959ad))
* **apps/next:** update environment variables and improve accessibility ([699428c](https://github.com/KevinDeBenedetti/dataset-generator/commit/699428ce588294efed48ec2bc5e747896e9db8d7))
* **apps/next:** update linting and formatting tools ([92a31be](https://github.com/KevinDeBenedetti/dataset-generator/commit/92a31be606c1a0c25205c23868eae36946b51624))
* **apps/server/services/dataset_reads.py:** ensure consistent formatting and remove unnecessary whitespace ([57448b1](https://github.com/KevinDeBenedetti/dataset-generator/commit/57448b134a115a6a068188c0128cbdd112f78b42))
* **apps/server/services/files.py, apps/server/services/qa.py:** update method calls and handle potential `None` values ([a4f9cf1](https://github.com/KevinDeBenedetti/dataset-generator/commit/a4f9cf11185ffd393868eb00ef7ae1e0996910f4))
* linting error ([d398214](https://github.com/KevinDeBenedetti/dataset-generator/commit/d3982141dc06deb9f3fef87255e3b464c7fc05c7))
* **release:** keep breaking-change commits on a minor bump pre-1.0 ([a920476](https://github.com/KevinDeBenedetti/dataset-generator/commit/a9204767ce83c17d5a1eb9d2b0611c6e05824019))
* **server:** update `/langfuse/export` and `/langfuse/preview` to use Langfuse directly ([b4ad06b](https://github.com/KevinDeBenedetti/dataset-generator/commit/b4ad06b6d8650c694c8e45a83877ba011f6efff8))


### Chores

* add Gitleaks configuration with example env allowlist ([c32afa7](https://github.com/KevinDeBenedetti/dataset-generator/commit/c32afa7132efc59e9d6661b9296d83cd01efc6b8))
* Add OpenAPI schema sync workflow and CORS configuration ([2ad5e7c](https://github.com/KevinDeBenedetti/dataset-generator/commit/2ad5e7c034d3a90aa3731ab97b21112f9283327f))
* **ci:** move release-please config and manifest to .github/release ([00f025d](https://github.com/KevinDeBenedetti/dataset-generator/commit/00f025d5bfb6bd8edfdb4eb4c3801369d1fd241b))
* **ci:** remove docs dispatch job from CI workflow ([fb971ad](https://github.com/KevinDeBenedetti/dataset-generator/commit/fb971ad50e3bbba37f9ac927653929cc6cbca4d6))
* cleanup TODO and remove unused API client barrel ([20ff0e2](https://github.com/KevinDeBenedetti/dataset-generator/commit/20ff0e27429c1cafa1029cfafad958d54482e836))
* **next:** refactor theme toggle and improve log console ([435e660](https://github.com/KevinDeBenedetti/dataset-generator/commit/435e6602c656d41066b70e1d8df1201606841fec))
* **pre-commit:** migrate from prek to standard pre-commit and add new hooks ([d88d7b0](https://github.com/KevinDeBenedetti/dataset-generator/commit/d88d7b0f1b0697f38edbc8c7618d61f0b4c92a20))
* **rate_limit:** update FastAPI dependency to version 0.138.2 ([4ec7f41](https://github.com/KevinDeBenedetti/dataset-generator/commit/4ec7f41aacf3048cc3078f040ee9351881f006ec))
* **server:** add PostgreSQL support, rate limiting, tests, and cleanup snapshots ([8307abd](https://github.com/KevinDeBenedetti/dataset-generator/commit/8307abd35b1b3db57cb136bf36d4c036a79be580))


### Code Refactoring

* **auth:** update rate-limiter to Redis and simplify auth routes ([6a6af74](https://github.com/KevinDeBenedetti/dataset-generator/commit/6a6af74cec6e714406a068de47fb28015e7f57d7))

## [0.8.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.7...v0.8.0) (2026-06-15)


### Features

* review architecture ([6285f6a](https://github.com/KevinDeBenedetti/dataset-generator/commit/6285f6a0eff3673bde0a7ea44fdcf8ebd5b5da9c))


### Bug Fixes

* ci - cd ([9de384d](https://github.com/KevinDeBenedetti/dataset-generator/commit/9de384d10399917f39c20a63743863541be21ebb))
* ci cd reusable ([1aaf336](https://github.com/KevinDeBenedetti/dataset-generator/commit/1aaf3365ec1cb5891eece3fa8b61381126402ab6))
* errors next ([0250645](https://github.com/KevinDeBenedetti/dataset-generator/commit/0250645d002c5d4358fae6a62f4a4ad54270a001))
* ports used ([030c7a6](https://github.com/KevinDeBenedetti/dataset-generator/commit/030c7a6d965f47cd1185ebcf798243eb90fc8774))
* ty errors ([ff7418d](https://github.com/KevinDeBenedetti/dataset-generator/commit/ff7418df76d411991741fc1d67b684a39b9c7987))

## [0.7.7](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.6...v0.7.7) (2026-01-27)


### Chores

* **deps-dev:** bump eslint-config-next in /apps/next ([4670feb](https://github.com/KevinDeBenedetti/dataset-generator/commit/4670feb3cba56aed07544cefed9064bf175078e3))

## [0.7.6](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.5...v0.7.6) (2026-01-27)


### Bug Fixes

* ci: add pull-requests permission to CI workflow ([1f52573](https://github.com/KevinDeBenedetti/dataset-generator/commit/1f5257347dedceab7961bba31127b21bcc60a218))
* dependabot group ([a8e0c2a](https://github.com/KevinDeBenedetti/dataset-generator/commit/a8e0c2aec773c53521b2df3d3da31692bce21710))
* update pull request permissions in CI workflow ([252347f](https://github.com/KevinDeBenedetti/dataset-generator/commit/252347f88a3f9ac56b204046fd420be689f54a7c))


### Chores

* **deps-dev:** bump @hey-api/openapi-ts in /apps/vue ([9fb2186](https://github.com/KevinDeBenedetti/dataset-generator/commit/9fb2186b8e6fecb92a7f412e33db489e002dcc98))
* **deps-dev:** bump @types/node from 25.0.6 to 25.0.10 in /apps/vue ([4415d51](https://github.com/KevinDeBenedetti/dataset-generator/commit/4415d51cf388bd383e40cdb2fbef8f95d4016317))
* **deps-dev:** bump eslint-config-next in /apps/next ([65abc8b](https://github.com/KevinDeBenedetti/dataset-generator/commit/65abc8b43be1e6ce244a0d013f87164d60142ff6))
* **deps-dev:** bump prettier from 3.7.4 to 3.8.1 in /apps/vue ([2641a71](https://github.com/KevinDeBenedetti/dataset-generator/commit/2641a71b5df307070ca9067514930fc780f83d43))
* **deps-dev:** bump vue-tsc from 3.2.2 to 3.2.3 in /apps/vue ([7b128ea](https://github.com/KevinDeBenedetti/dataset-generator/commit/7b128ea289fb39c883943cb107006518b74234f4))
* **deps:** bump pyasn1 in the uv group across 1 directory ([02d8174](https://github.com/KevinDeBenedetti/dataset-generator/commit/02d8174bcc2f91a845315beea4e62f41a4e06574))
* **deps:** bump the uv group across 1 directory with 4 updates ([55655a1](https://github.com/KevinDeBenedetti/dataset-generator/commit/55655a17bd9b1e22037f92ab8197e9b1dd2bbfba))
* **deps:** update dependencies in next and vue apps ([79b7f8c](https://github.com/KevinDeBenedetti/dataset-generator/commit/79b7f8c72089dd2553a7f11e92749b922e424ec1))

## [0.7.5](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.4...v0.7.5) (2026-01-15)


### Bug Fixes

* add permissions to CI workflows to enhance security ([8c724d2](https://github.com/KevinDeBenedetti/dataset-generator/commit/8c724d2ef265af24dd8736ccb0811c2c3e4cc3ef))
* update dependencies to resolve security alerts ([193965a](https://github.com/KevinDeBenedetti/dataset-generator/commit/193965aa83429693b611b3cca213b1f7d5e751b6))

## [0.7.4](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.3...v0.7.4) (2026-01-14)


### Bug Fixes

* for code scanning alert no. 8: Workflow does not contain permissions ([24ebfb3](https://github.com/KevinDeBenedetti/dataset-generator/commit/24ebfb3e1ac8e49e7bee448f6ec4816678144e5e))

## [0.7.3](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.2...v0.7.3) (2026-01-13)


### Chores

* **deps:** bump virtualenv in the uv group across 1 directory ([471002d](https://github.com/KevinDeBenedetti/dataset-generator/commit/471002d55d02beb349d0be29df022130b883ed99))

## [0.7.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.1...v0.7.2) (2026-01-11)


### Chores

* **deps-dev:** bump @hey-api/openapi-ts in /apps/next ([e24ddf4](https://github.com/KevinDeBenedetti/dataset-generator/commit/e24ddf41b420bfe05b86e929ffc49bc265acd8c5))
* **deps-dev:** bump @hey-api/openapi-ts in /apps/vue ([3c3d080](https://github.com/KevinDeBenedetti/dataset-generator/commit/3c3d0809deb7cbeb350781fa948ad4c0bf13ffb2))
* **deps-dev:** bump @types/node from 25.0.3 to 25.0.6 in /apps/next ([cd7aeff](https://github.com/KevinDeBenedetti/dataset-generator/commit/cd7aeff40181d8f1f930b7bba24a6770ca88c96a))
* **deps-dev:** bump @types/node from 25.0.3 to 25.0.6 in /apps/vue ([ed72542](https://github.com/KevinDeBenedetti/dataset-generator/commit/ed725428616f0b3a31b630b41e2e7b497b2deb41))
* **deps-dev:** bump @types/react from 19.2.7 to 19.2.8 in /apps/next ([5041245](https://github.com/KevinDeBenedetti/dataset-generator/commit/5041245faa08c994c291ba539d71cb333d51d151))
* **deps-dev:** bump ty from 0.0.7 to 0.0.11 ([7c58c23](https://github.com/KevinDeBenedetti/dataset-generator/commit/7c58c2315327b31d052775369ad6d535d7c515e9))
* **deps-dev:** bump vite from 7.3.0 to 7.3.1 in /apps/vue ([c7b962b](https://github.com/KevinDeBenedetti/dataset-generator/commit/c7b962bd798e9c3474aa408b44d1eb5f2d71f6bd))
* **deps-dev:** bump vue-tsc from 3.2.1 to 3.2.2 in /apps/vue ([587e0e1](https://github.com/KevinDeBenedetti/dataset-generator/commit/587e0e1031acb1423c123387e8a5629d464de720))
* **deps:** bump @tanstack/react-query in /apps/next ([7f5093e](https://github.com/KevinDeBenedetti/dataset-generator/commit/7f5093ebb299073ac7a1ad98fa28760e4d7b7daf))
* **deps:** bump instructor from 1.13.0 to 1.14.1 ([bb7e1b8](https://github.com/KevinDeBenedetti/dataset-generator/commit/bb7e1b80eeda807c0ddc6f1716ccd5c9334d10d5))
* **deps:** bump openai from 2.14.0 to 2.15.0 ([e84c48e](https://github.com/KevinDeBenedetti/dataset-generator/commit/e84c48e40dba8f53f0df32b0c30147c31b6b3d2d))
* **deps:** bump scrapy from 2.13.4 to 2.14.0 ([64dcbb1](https://github.com/KevinDeBenedetti/dataset-generator/commit/64dcbb157940182e1fcb685e18aec8a5c5cb2d4d))
* **deps:** bump sqlmodel from 0.0.30 to 0.0.31 ([cc14626](https://github.com/KevinDeBenedetti/dataset-generator/commit/cc14626008f59aaf4e6030fb2610dcd2dedbf375))

## [0.7.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.7.0...v0.7.1) (2026-01-02)


### Chores

* **deps-dev:** bump eslint-config-next in /apps/next ([20b737e](https://github.com/KevinDeBenedetti/dataset-generator/commit/20b737ebcb23b61ae462efc24ff46eff1e5848e7))
* **deps-dev:** bump prek from 0.2.23 to 0.2.25 ([7318809](https://github.com/KevinDeBenedetti/dataset-generator/commit/7318809def44cd8ea04725db42531d29168dd724))
* **deps-dev:** bump ty from 0.0.5 to 0.0.7 ([df49c45](https://github.com/KevinDeBenedetti/dataset-generator/commit/df49c45397194cabd440734c0bc42fe787e01087))
* **deps-dev:** bump vue-tsc from 3.2.0 to 3.2.1 in /apps/vue ([546f7cf](https://github.com/KevinDeBenedetti/dataset-generator/commit/546f7cf284677e6486ea59b6a3d31d34a4b7488b))
* **deps:** bump langfuse from 3.11.1 to 3.11.2 ([d5b95a6](https://github.com/KevinDeBenedetti/dataset-generator/commit/d5b95a666b67091518bc5a83d194f83342237f6f))
* **deps:** bump sqlmodel from 0.0.27 to 0.0.30 ([abae2f3](https://github.com/KevinDeBenedetti/dataset-generator/commit/abae2f3ac02b32fd8d825f5a3356c3ec7054b56b))

## [0.7.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.6.0...v0.7.0) (2025-12-21)


### Features

* add generation & download code cover Codecov ([c3278a3](https://github.com/KevinDeBenedetti/dataset-generator/commit/c3278a3c826e616431ab915e6cbb6224ed875cdf))


### Bug Fixes

* normalize python-version input in CI workflows ([01f865d](https://github.com/KevinDeBenedetti/dataset-generator/commit/01f865d5c81bd69899782de8d8b367f11ccb50c3))
* remove bun-image references from CI workflows ([435dee4](https://github.com/KevinDeBenedetti/dataset-generator/commit/435dee497addbbda6346ec67a5f50e190d51f98a))
* update CI workflows for linting and testing steps ([e03a270](https://github.com/KevinDeBenedetti/dataset-generator/commit/e03a270bb11ab97c4d666fb5d84cf96a4d728623))

## [0.6.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.5.0...v0.6.0) (2025-12-21)


### Features

* add coverage cover HTML ([c0473f9](https://github.com/KevinDeBenedetti/dataset-generator/commit/c0473f9a23526ae227ce9c41a2c38276f9c6127c))
* add global tests pytest ([656825f](https://github.com/KevinDeBenedetti/dataset-generator/commit/656825fa94db56c329faeb5cae042d3ad614ae7d))
* add optimization Docker & benchmark scripts ([44881ac](https://github.com/KevinDeBenedetti/dataset-generator/commit/44881ac05bf8683a1b4f6ec84adc345dc851bc6f))
* add unit tests and coverage reporting to CI/CD workflow ([58aee1d](https://github.com/KevinDeBenedetti/dataset-generator/commit/58aee1d7fcdf099b913df3d1e8099a31615d447d))
* add unit tests and refactor CI workflows for improved testing coverage ([1f9f693](https://github.com/KevinDeBenedetti/dataset-generator/commit/1f9f6934fe11784ee379d7137b112b3561dc3694))
* add unit tests and refactor CI workflows for improved testing coverage ([75b83be](https://github.com/KevinDeBenedetti/dataset-generator/commit/75b83bec2de6aaf3eaa8a9de924431910f7633a6))
* add unit tests and refactor CI workflows for improved testing coverage ([6a549ed](https://github.com/KevinDeBenedetti/dataset-generator/commit/6a549ede0a991016d3b7e7574aa66aac64602111))
* add unit tests for Langfuse integration ([67f9562](https://github.com/KevinDeBenedetti/dataset-generator/commit/67f95624d98eb921d5740a13cd8da82b6ebc6abd))


### Bug Fixes

* add config relative files pytest ([47adc00](https://github.com/KevinDeBenedetti/dataset-generator/commit/47adc00e2432e4e27522f77a70a3f901b870bdfe))
* add coverage configuration for relative file paths ([81e423b](https://github.com/KevinDeBenedetti/dataset-generator/commit/81e423b4e6aa39c72eea9cb2ebb3339ffa1c79ad))
* add environment variable for coverage and update coverage source in pytest configuration ([257c74d](https://github.com/KevinDeBenedetti/dataset-generator/commit/257c74dc859e4fbdf3a2f31f594b3979535c1fd4))
* add minimum coverage thresholds for coverage reports ([7503d94](https://github.com/KevinDeBenedetti/dataset-generator/commit/7503d943bcfa37ab2e47b11a708c439804976368))
* add relative_files to coverage config ([434506b](https://github.com/KevinDeBenedetti/dataset-generator/commit/434506bb3191dd4f12d6ea449bd6a216e5652aa0))
* correct paths ([7b601ad](https://github.com/KevinDeBenedetti/dataset-generator/commit/7b601adb9087377b1bacb680636ad1f217c4ff07))
* improve ci & warnings ([8a1a6d5](https://github.com/KevinDeBenedetti/dataset-generator/commit/8a1a6d592d07328687951e6397bbf048fe3533ec))
* normalize similarity_threshold handling and improve test readability ([e63a63b](https://github.com/KevinDeBenedetti/dataset-generator/commit/e63a63b5c8538cd96521e46425e3e75b7259a3f2))
* refactor CI/CD workflow for unit tests and coverage reporting ([a46dcea](https://github.com/KevinDeBenedetti/dataset-generator/commit/a46dcea8943808bdcc0703badc3fe8bd8ba8d735))
* remove bun-image references from CI workflows ([e59e02d](https://github.com/KevinDeBenedetti/dataset-generator/commit/e59e02d7d9f6051508467b6a50bb237758d743ff))
* remove redundant coverage path conversion step ([852a43c](https://github.com/KevinDeBenedetti/dataset-generator/commit/852a43c2d3e552b1abf878525c6fc2e7b0abadc5))
* remove type ignore comments for better type checking ([3e218c0](https://github.com/KevinDeBenedetti/dataset-generator/commit/3e218c0dea316240ef2e547558a823cd1688eb7f))
* remove type ignore comments for better type checking ([3c5172e](https://github.com/KevinDeBenedetti/dataset-generator/commit/3c5172edc0caef5e3ce5eb556f8ea3fba607d0b3))
* remove type ignore comments for better type checking ([b3d1752](https://github.com/KevinDeBenedetti/dataset-generator/commit/b3d1752b85af97dfe8b0485a2cd4640c37e594bc))
* remove type ignore comments for better type checking ([ea0c2e4](https://github.com/KevinDeBenedetti/dataset-generator/commit/ea0c2e4ce83e876a35e24b0b3b2f8556f6227105))
* translate to english ([6f557fe](https://github.com/KevinDeBenedetti/dataset-generator/commit/6f557fead82630d8a20cf220616eb96a4a158e97))
* update coverage configuration for pytest to include relative paths ([cd62aeb](https://github.com/KevinDeBenedetti/dataset-generator/commit/cd62aeb360da3389abc99178355f8759db989c09))
* update coverage path for PR comments ([44ad708](https://github.com/KevinDeBenedetti/dataset-generator/commit/44ad7086556ddf132459ea853d63908f56c834b3))
* update coverage paths and reports in CI workflow ([4b812ef](https://github.com/KevinDeBenedetti/dataset-generator/commit/4b812ef7070abceb699ea3a7c99896790f409bb7))
* update coverage source configuration to use current directory ([6b6a791](https://github.com/KevinDeBenedetti/dataset-generator/commit/6b6a791faefdacac2fe85bd3a84019945c21b07c))
* update coverage source path to apps/server ([5395ad5](https://github.com/KevinDeBenedetti/dataset-generator/commit/5395ad59e3fb8286fce9c7b7b9ded7286f601b2a))
* update coverage source to target the server directory ([321422a](https://github.com/KevinDeBenedetti/dataset-generator/commit/321422a80f73b3fe1090dc5f7150a3f2624abfc1))
* update coverage step to convert paths to relative and move coverage data file ([d6d0249](https://github.com/KevinDeBenedetti/dataset-generator/commit/d6d02490864d78dd84819248786931470d35366e))
* update dependencies and improve configuration files ([9b098cd](https://github.com/KevinDeBenedetti/dataset-generator/commit/9b098cdfc2bd0669507f0f14e563de0ed5234558))
* update documentation and scripts for consistency and clarity ([abe76d1](https://github.com/KevinDeBenedetti/dataset-generator/commit/abe76d117e00a01525cb93cb9e933b5aff51d35b))
* update unit test coverage configuration and paths ([5e4f046](https://github.com/KevinDeBenedetti/dataset-generator/commit/5e4f046914aff1ec93491ae63d5ff376e621e9b2))
* update uv setup in lint workflow for consistency and versioning ([874bfd1](https://github.com/KevinDeBenedetti/dataset-generator/commit/874bfd18b30fbfe65aa7ba9d4b39c3d4e4b64404))
* update workflow CI for improve cov ([4c52853](https://github.com/KevinDeBenedetti/dataset-generator/commit/4c52853c47232af94480d6340615856af8677b1e))


### Chores

* update dependencies and improve Makefile commands ([4866843](https://github.com/KevinDeBenedetti/dataset-generator/commit/4866843d855020bf0fa07750c93b7b053378f0e4))


### Code Refactoring

* update response models and type hints across multiple services and pipelines ([ac7d113](https://github.com/KevinDeBenedetti/dataset-generator/commit/ac7d113a32069c4000f6ebab09d7bc2e07057273))

## [0.5.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.4.2...v0.5.0) (2025-12-14)


### Features

* add next to codebase ([dba2a78](https://github.com/KevinDeBenedetti/dataset-generator/commit/dba2a78fdadfee8770bd23398c63f37f49b2ba24))
* add UI components and hooks for improved functionality ([bf22a8a](https://github.com/KevinDeBenedetti/dataset-generator/commit/bf22a8ae6a2f465177bae249db354fd8aecac889))
* reorganize release config ([360731e](https://github.com/KevinDeBenedetti/dataset-generator/commit/360731e2e592c6745f6a5a0ecf2aa4f1f244caa4))
* update linting process and improve logging configuration ([af4d03c](https://github.com/KevinDeBenedetti/dataset-generator/commit/af4d03cc46dba4378143d4e2c168ce381d6ee50f))
* update setup process and Docker configuration for improved client initialization ([a25dcaa](https://github.com/KevinDeBenedetti/dataset-generator/commit/a25dcaadb08aa6c2914c5080d95dd0664815b8ff))


### Bug Fixes

* correct file paths in the Release Please configuration ([b1d664c](https://github.com/KevinDeBenedetti/dataset-generator/commit/b1d664cd12a8d751e4a9b244088ffed2474ffecc))
* correct the directory paths in the Dependabot configuration file ([208f015](https://github.com/KevinDeBenedetti/dataset-generator/commit/208f0159a735d8a3c80ba4d0db746ef4c0a3feca))
* correct the working directory for dependency installation in the lint-next job ([3ec4556](https://github.com/KevinDeBenedetti/dataset-generator/commit/3ec4556fef3473cccbf539235a75eb8d7ca22dcf))
* update directory paths in release-please configuration files for consistency ([b0a1d6d](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0a1d6de9d6e5ffd025869f88c640ae686a4c45c))
* update lint paths ([55044a3](https://github.com/KevinDeBenedetti/dataset-generator/commit/55044a3d04b6a2d3068981ba1d74b838fe2f7793))
* update lint script to improve clarity ([b743168](https://github.com/KevinDeBenedetti/dataset-generator/commit/b7431685e9bba5b3ae2f43637bc26910430de644))
* update package ecosystem from npm to bun in Dependabot configuration ([6529576](https://github.com/KevinDeBenedetti/dataset-generator/commit/65295766c8b08f13b2fbf58786be0af9710f39ac))
* update package key in configuration files for consistency ([b3cf342](https://github.com/KevinDeBenedetti/dataset-generator/commit/b3cf3428cce84d80f68be2856c523b1d6f75fc5e))


### Chores

* **deps-dev:** bump @types/node from 20.19.27 to 25.0.2 in /apps/next ([2ed839e](https://github.com/KevinDeBenedetti/dataset-generator/commit/2ed839e629340cfab6e8482b0727cc606bc46659))
* **deps:** bump react-dom from 19.2.1 to 19.2.3 in /apps/next ([f56f073](https://github.com/KevinDeBenedetti/dataset-generator/commit/f56f073724af486bb537a6cfa197d336935d89a7))


### Code Refactoring

* harmonize code style and improve readability across multiple files ([fe3f1a8](https://github.com/KevinDeBenedetti/dataset-generator/commit/fe3f1a85a7f091d1249d5b837f944c2ba38c6112))

## [0.4.2](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.4.1...v0.4.2) (2025-12-06)


### Bug Fixes

* code structure for improved readability and maintainability ([37b99b4](https://github.com/KevinDeBenedetti/dataset-generator/commit/37b99b4a455aefb8fcf8bdc0171ac5eddc8718bb))
* restructure Dockerfiles for client and server services ([c10e069](https://github.com/KevinDeBenedetti/dataset-generator/commit/c10e0695e8520cfb7fa06ffa31998b6253704541))
* update import paths to reflect new project structure ([886e326](https://github.com/KevinDeBenedetti/dataset-generator/commit/886e32681e8e377d16c9f10ae95c17405c5e2723))
* update linting workflow to use bun and remove pnpm references ([5f04599](https://github.com/KevinDeBenedetti/dataset-generator/commit/5f045994d3b6517f8e5e32346e23a3af9bb9b72b))

## [0.4.1](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.4.0...v0.4.1) (2025-12-06)


### Chores

* **deps-dev:** bump @hey-api/openapi-ts in /apps/client ([ae20f9b](https://github.com/KevinDeBenedetti/dataset-generator/commit/ae20f9b6cdda04c37ac2bb1af535caaccac7ba95))
* **deps-dev:** bump eslint-plugin-vue in /apps/client ([3ad03bd](https://github.com/KevinDeBenedetti/dataset-generator/commit/3ad03bd1a49aea8d4d4068d36a2780accf80cde7))
* **deps-dev:** bump prettier from 3.6.2 to 3.7.4 in /apps/client ([1fa3b3a](https://github.com/KevinDeBenedetti/dataset-generator/commit/1fa3b3abdf73d746d3bb50bd2b6680c10c83814f))
* **deps:** bump @vueuse/core from 13.9.0 to 14.1.0 in /apps/client ([1d8a84e](https://github.com/KevinDeBenedetti/dataset-generator/commit/1d8a84eddfc77ec637c3360f1db1505933963d26))
* **deps:** bump lucide-vue-next in /apps/client ([cf40873](https://github.com/KevinDeBenedetti/dataset-generator/commit/cf40873667a5bf06828adf7ab25fdb1fac00d506))
* update CD workflow and fix package name in release manifest ([00451c2](https://github.com/KevinDeBenedetti/dataset-generator/commit/00451c20cc9cd96b2edd5982384303a5651d5744))
* update release-please configuration to include changelog sections ([e585732](https://github.com/KevinDeBenedetti/dataset-generator/commit/e585732f6265f25f7ae58493c71aab71260ef11f))


### Code Refactoring

* code structure for improved readability and maintainability ([70d25ce](https://github.com/KevinDeBenedetti/dataset-generator/commit/70d25ce11dd8fb38f2f81c82cf9386b4a820bdeb))

## [0.4.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.3.0...v0.4.0) (2025-12-06)


### Features

* add dependabot configuration for npm and uv package updates ([2e9a14f](https://github.com/KevinDeBenedetti/dataset-generator/commit/2e9a14f635cff2fa173260ec856455303737806d))
* restructure Docker setup with new Dockerfiles and docker-compose configuration ([3f145b0](https://github.com/KevinDeBenedetti/dataset-generator/commit/3f145b0f9c0db665f8d656337b213ba68cac2b34))


### Bug Fixes

* add path for pnpm cache ([2c4da72](https://github.com/KevinDeBenedetti/dataset-generator/commit/2c4da72be89cb0c002dc3e271fd6af16648a739c))
* comment out unit-tests job in CI workflow ([5ac98f5](https://github.com/KevinDeBenedetti/dataset-generator/commit/5ac98f5de30ccb914d87b454027a45f9191062b1))
* correct entries for lint ([b3596bb](https://github.com/KevinDeBenedetti/dataset-generator/commit/b3596bb03e85bf9bd84d189459f8bbebfcc41612))
* refactor CI workflow to use centralized version management ([7b67816](https://github.com/KevinDeBenedetti/dataset-generator/commit/7b67816a567570238e3b57b499ec3e3efdd32d07))
* remove obsolete Makefile targets for common, FastAPI, Husky, and Vue setups ([edfa63b](https://github.com/KevinDeBenedetti/dataset-generator/commit/edfa63be29975f3bce78d9d13008e3435907a2b5))
* remove push trigger from CI workflow ([9849a98](https://github.com/KevinDeBenedetti/dataset-generator/commit/9849a986eaf4034f3692327194f389a7e962546d))
* remove unused app-port variable from lint job configuration ([64651f9](https://github.com/KevinDeBenedetti/dataset-generator/commit/64651f90371c3070f86248e0bdac08267d606661))
* update baseline-browser-mapping to version 2.9.4 and fastapi to version 0.124.0 ([f8325b6](https://github.com/KevinDeBenedetti/dataset-generator/commit/f8325b6f25cfc65e9c1037ebd2e94836f68853c1))
* update client dependencies installation to use frozen lockfile ([551cac3](https://github.com/KevinDeBenedetti/dataset-generator/commit/551cac3c7e016f07b121b513e32b4afffca832ce))
* update lint job dependencies and configuration ([b95217f](https://github.com/KevinDeBenedetti/dataset-generator/commit/b95217f4a13a1d83293af19d1003b5ada8dbacd1))

## [0.3.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.2.0...v0.3.0) (2025-10-20)


### Features

* add env vars in ci workflow ([fa00eef](https://github.com/KevinDeBenedetti/dataset-generator/commit/fa00eefa5ce25dd1f28cf1efb84514391734eec1))
* add make-library ([36874a6](https://github.com/KevinDeBenedetti/dataset-generator/commit/36874a6838d7235d5b2374688ce537cb2d22e2b8))
* update Makefile and Docker configurations for improved build process and environment variables ([7f1e251](https://github.com/KevinDeBenedetti/dataset-generator/commit/7f1e251283aae14e336fe93d9e675d28d3b3f2ad))
* update Node.js and pnpm versions in lint workflow ([593e929](https://github.com/KevinDeBenedetti/dataset-generator/commit/593e929bdb1629683fb00e61fb575b2b6601a544))

## [0.2.0](https://github.com/KevinDeBenedetti/dataset-generator/compare/v0.1.0...v0.2.0) (2025-10-10)


### Features

* add a workflow CI  & husky for Python linting ([928a324](https://github.com/KevinDeBenedetti/dataset-generator/commit/928a3248652148c6b6122ebbadd22389fea3f33b))
* add accordion components with props and slots management ([af2beb5](https://github.com/KevinDeBenedetti/dataset-generator/commit/af2beb5a67f10cb4553a7e3c184099e7e7221916))
* add analysis and cleaning functions after dataset generation, and add index files for Skeleton and Table components ([63551e1](https://github.com/KevinDeBenedetti/dataset-generator/commit/63551e17fc6a1098dbeaed88dd54e678792d2361))
* add cache config & api ([8f03907](https://github.com/KevinDeBenedetti/dataset-generator/commit/8f03907fab639b851debf047f00bd67a2c5cced9))
* add client vue js ([cfd48ed](https://github.com/KevinDeBenedetti/dataset-generator/commit/cfd48ede405d7544a3808a5d0af1f784b33caa20))
* add components for managing questions and answers in the ([b433699](https://github.com/KevinDeBenedetti/dataset-generator/commit/b4336999598ca8cc2e4ef08f1c9d4a53171dc563))
* add components for the select, including Select, SelectContent, SelectGroup, SelectItem, SelectItemText, SelectLabel, SelectScrollDownButton, SelectScrollUpButton, SelectSeparator, SelectTrigger, and ([04e66f1](https://github.com/KevinDeBenedetti/dataset-generator/commit/04e66f129bd4c064a073dc1162a20a6e4ac5fc7e))
* add configuration management and logging setup; remove obsolete cache module ([46fcb99](https://github.com/KevinDeBenedetti/dataset-generator/commit/46fcb99d084a2f709bb4810486623ca31a04039f))
* add dataset analysis and cleaning features to GenerateDataset component ([2f1fc7d](https://github.com/KevinDeBenedetti/dataset-generator/commit/2f1fc7d1a87835e6ed80036ce50f9cc3b5929266))
* add dataset generation component and status stepper ([e19ee89](https://github.com/KevinDeBenedetti/dataset-generator/commit/e19ee898cfcffe0e73bb1e12b65aee29249ace05))
* add dataset ID handling for analysis and cleaning, and modify dataset name in generation request ([a955349](https://github.com/KevinDeBenedetti/dataset-generator/commit/a95534919bbb23773884fa1a389b668ca23a646e))
* add dataset ID in responses and improve error handling ([9e32364](https://github.com/KevinDeBenedetti/dataset-generator/commit/9e32364d8de6c84b325cdfbb5c6085e9b8140b4b))
* add DatasetAnalyze and DatasetGenerate components with dataset processing functionality ([639944c](https://github.com/KevinDeBenedetti/dataset-generator/commit/639944c428ade594414506e56f3f96f4c08d4402))
* add DatasetClean component and update dataset-related components for improved data handling ([99d3a11](https://github.com/KevinDeBenedetti/dataset-generator/commit/99d3a118606c49be42b9fef9ba910226dba57af6))
* add DatasetResults component to display generated dataset statistics and Q&A pairs ([f7c4ce4](https://github.com/KevinDeBenedetti/dataset-generator/commit/f7c4ce4836b883105d8d71de8deaaf20f54edf55))
* add docker compose configuration for dataset API service ([0f47ead](https://github.com/KevinDeBenedetti/dataset-generator/commit/0f47ead5f695e5fd20b38aeb775844a900b18a06))
* add endpoints & performance QA ([9ee9045](https://github.com/KevinDeBenedetti/dataset-generator/commit/9ee904525517ff34917d7f0f46c5b2a3c2f424e9))
* add fastapi ([1389ec0](https://github.com/KevinDeBenedetti/dataset-generator/commit/1389ec089a5223b146f5e792872c4a6332ddc15f))
* add fonctionalities for datasets & improve scraping ([8c3bff1](https://github.com/KevinDeBenedetti/dataset-generator/commit/8c3bff15e3584b03503dacbcc9ca4a0ab472d684))
* add human_reviewed column to qa_sources table ([286b9f4](https://github.com/KevinDeBenedetti/dataset-generator/commit/286b9f484b5694cdae5e01bd9e410db136297a65))
* add human_reviewed field to QASource and UnitQuestionAnswerResponse models ([1dbd388](https://github.com/KevinDeBenedetti/dataset-generator/commit/1dbd3887fa8d62e401a7345451d9280e8e249f76))
* add langfuse export & sonner ui ([c62794e](https://github.com/KevinDeBenedetti/dataset-generator/commit/c62794ec9f816ae54f305aace8a84d15ecfd9388))
* add last migration ([46e20d9](https://github.com/KevinDeBenedetti/dataset-generator/commit/46e20d91f71599655def3070d6c6a0844ea9a74c))
* add multi-language support and update dataset generation endpoints ([e6c346b](https://github.com/KevinDeBenedetti/dataset-generator/commit/e6c346b7ab410f669ba34e7d7f73671b37a36f72))
* add openai route& LLMService ([8677e14](https://github.com/KevinDeBenedetti/dataset-generator/commit/8677e14e2fdf5323ba4ffaf63f89b1c2927aae27))
* add pagination and improve data management in DatasetDetail component ([c79550f](https://github.com/KevinDeBenedetti/dataset-generator/commit/c79550faf8fba968a01c7e402764e00bdd164f79))
* add pagination components with props and slots management ([6cb88a7](https://github.com/KevinDeBenedetti/dataset-generator/commit/6cb88a7a99815a746567b673202d560a50866916))
* add relationships for Dataset and PageSnapshot models, and implement dataset deletion endpoint ([df89391](https://github.com/KevinDeBenedetti/dataset-generator/commit/df89391ffdc0c234f28147d05d76694d21d8c385))
* add release-please configuration for prerelease with 'rc' type ([8a1c670](https://github.com/KevinDeBenedetti/dataset-generator/commit/8a1c670c32297c90cef97253e4a8be6509d54b07))
* add release-please configuration for regular release ([8a1c670](https://github.com/KevinDeBenedetti/dataset-generator/commit/8a1c670c32297c90cef97253e4a8be6509d54b07))
* add request and response models for dataset generation ([4d866c1](https://github.com/KevinDeBenedetti/dataset-generator/commit/4d866c14c94e8adf046c5a5b2de82c124b85c2fb))
* add response models for dataset endpoints and improve request handling ([2d9c386](https://github.com/KevinDeBenedetti/dataset-generator/commit/2d9c386fcbcbff8d4ef6e03c83c33f843a15a5b2))
* add response models for Q&A items and improve response handling ([86a38a0](https://github.com/KevinDeBenedetti/dataset-generator/commit/86a38a0fc3aacd30d793b737286de6e83dbacb52))
* add router with q / a & dependencies ([02a4e10](https://github.com/KevinDeBenedetti/dataset-generator/commit/02a4e10c540419186bc495f5c8d3d9e9c62f9b04))
* Add Server-Sent Events (SSE) client implementation and related types ([9079351](https://github.com/KevinDeBenedetti/dataset-generator/commit/907935195b822f8f60bda673d6bf7a88953d96ff))
* add services - data & QA - models - routes ([e7d9a88](https://github.com/KevinDeBenedetti/dataset-generator/commit/e7d9a88ae92af2fab7cca4b9af37f7295d6d0fe3))
* add sqlite & refactor ([da39394](https://github.com/KevinDeBenedetti/dataset-generator/commit/da393940aede8feb9419b48a927140aa39195b50))
* add stores for dataset management and generation, integrate axios for API calls ([f3871d5](https://github.com/KevinDeBenedetti/dataset-generator/commit/f3871d5c2a83a6c95d9e07da724b2471c10e817a))
* add support for dynamic LLM models and improve configuration management ([8f0e267](https://github.com/KevinDeBenedetti/dataset-generator/commit/8f0e26761491aa5c33ab3b6f73b407d90818bb83))
* add table components and dataset management features in DatasetView ([11cb25c](https://github.com/KevinDeBenedetti/dataset-generator/commit/11cb25c8363e06f282205faca6c6a6420eb64045))
* add tests ([ad1c488](https://github.com/KevinDeBenedetti/dataset-generator/commit/ad1c48860e178da0f319410167a31ab9dde97c43))
* add the functionality to visualize dataset details, including data loading and handling loading/error states ([bd5230a](https://github.com/KevinDeBenedetti/dataset-generator/commit/bd5230a2c343398c7ace6b918d539360f00a1386))
* code structure & init ([b7b97bb](https://github.com/KevinDeBenedetti/dataset-generator/commit/b7b97bb9690b72aa26fc65ddfd5b0c0859081b1f))
* create release-please manifest for package management ([8a1c670](https://github.com/KevinDeBenedetti/dataset-generator/commit/8a1c670c32297c90cef97253e4a8be6509d54b07))
* create reusable UI components for badges, cards, navigation menus, scroll areas, and separators ([f7c4ce4](https://github.com/KevinDeBenedetti/dataset-generator/commit/f7c4ce4836b883105d8d71de8deaaf20f54edf55))
* enhance OWUI API with improved error handling and URL utilities ([3891b5f](https://github.com/KevinDeBenedetti/dataset-generator/commit/3891b5f2c57df30db6c7e2ef66779612ad5a1adc))
* enrich README with advanced export capabilities and detailed workflow ([60c9db9](https://github.com/KevinDeBenedetti/dataset-generator/commit/60c9db94ef4cb6957f20b24967a094e5364fd681))
* exclude URLs folder in .gitignore ([8d735b8](https://github.com/KevinDeBenedetti/dataset-generator/commit/8d735b8066d3b346981e77565b21e67e5a68850a))
* implement dataset generation and analysis functionality with error handling ([8a61709](https://github.com/KevinDeBenedetti/dataset-generator/commit/8a61709fa4478a33d22e50319edfbf691b0e27c4))
* implement DatasetView for managing datasets with a placeholder for future functionality ([f7c4ce4](https://github.com/KevinDeBenedetti/dataset-generator/commit/f7c4ce4836b883105d8d71de8deaaf20f54edf55))
* improve pagination parameter handling in Q&A endpoint ([76c960c](https://github.com/KevinDeBenedetti/dataset-generator/commit/76c960c09bdea377d96aec3056a3282fc72ed7fc))
* improve treatments QA with owui ([7ec7dbd](https://github.com/KevinDeBenedetti/dataset-generator/commit/7ec7dbdefacc3e87cc4e853c51600de2d77c2f77))
* integrate DatasetResults component into GenerateDataset for displaying results after generation ([f7c4ce4](https://github.com/KevinDeBenedetti/dataset-generator/commit/f7c4ce4836b883105d8d71de8deaaf20f54edf55))
* **langfuse:** add Langfuse integration with dataset management ([e596fbe](https://github.com/KevinDeBenedetti/dataset-generator/commit/e596fbe6f5a14fb275bb77f8e9f898e480464bd6))
* **langfuse:** improve Langfuse integration with environment variable checks and logging ([286539c](https://github.com/KevinDeBenedetti/dataset-generator/commit/286539c703963be4ba09c770e47ff79051d074b4))
* refactor configuration and data management, add tests for URLs handling ([31579e6](https://github.com/KevinDeBenedetti/dataset-generator/commit/31579e67cf8979a873eae68a38916627baee9a68))
* refactor dataset components for improved data handling and UI updates ([449c9cb](https://github.com/KevinDeBenedetti/dataset-generator/commit/449c9cbcc474e22cac555a5f098a210a6aa2856e))
* refactor dataset service and enhance similarity analysis functions ([a1e0c8c](https://github.com/KevinDeBenedetti/dataset-generator/commit/a1e0c8c6f770a35e2b415ed75fe9d91db3518f1f))
* refactor DatasetDetail component by removing DatasetStats and integrating its functionality directly ([c64b17f](https://github.com/KevinDeBenedetti/dataset-generator/commit/c64b17f2f6e3c8b5ca5dd47a3bc48a35bddce03b))
* refactor navigation links to use RouterLink for improved routing ([4e7c596](https://github.com/KevinDeBenedetti/dataset-generator/commit/4e7c5963e5c5888565977955e7892e55b422e9d9))
* refactor scraping models and update dataset API ([aceb716](https://github.com/KevinDeBenedetti/dataset-generator/commit/aceb716c6e3246095555c306ff34d5b394e28d9c))
* remove DatasetResults and GenerateDataset components, and reorganize code for better structure ([b0366c3](https://github.com/KevinDeBenedetti/dataset-generator/commit/b0366c3daf78929d1f7eb79c1a7a601195a3c935))
* restructure dataset API and enhance URL processing with validation ([0999047](https://github.com/KevinDeBenedetti/dataset-generator/commit/0999047dfad3356547319dee6dd6ab39195ffafb))
* update dataset endpoint paths for consistency and clarity ([2726421](https://github.com/KevinDeBenedetti/dataset-generator/commit/2726421e9c3ae748540c377208444ed19c4fd194))
* update dataset generation and results components with new models and UI enhancements ([b5ccb62](https://github.com/KevinDeBenedetti/dataset-generator/commit/b5ccb629009547c78221eb084c48fd292369ca7d))
* update index title, enhance dataset management components, and add loading/error/empty states ([8f11d16](https://github.com/KevinDeBenedetti/dataset-generator/commit/8f11d165f228c4e8c26fa49b29990131532d6591))
* update target_language handling and restore utils functions ([1660d82](https://github.com/KevinDeBenedetti/dataset-generator/commit/1660d8281c280f29bd658149dbe171bd98964d91))


### Bug Fixes

* add ESLint configuration and improve formatting settings in VSCode ([ad39181](https://github.com/KevinDeBenedetti/dataset-generator/commit/ad391815a429b06f8cbb734b100966ee4be47d5b))
* add missing comma in response interceptor error handling ([ab0cdee](https://github.com/KevinDeBenedetti/dataset-generator/commit/ab0cdee7ef9f8ed7787e4f147d774609b2bb1311))
* clean scraper.py ([bddcc1e](https://github.com/KevinDeBenedetti/dataset-generator/commit/bddcc1eaafe9c4193f0de55fcea7571db32ad6db))
* code changes to enhance functionality and improve performance ([fa74c9d](https://github.com/KevinDeBenedetti/dataset-generator/commit/fa74c9dd653ce251e22bc6f8089a9a77ef1316f2))
* correct access to dataset state in selectDataset and deleteDataset ([2876557](https://github.com/KevinDeBenedetti/dataset-generator/commit/2876557ebc48315f20778721e8496834c3a877c2))
* correct format & syntax errors ([1287eab](https://github.com/KevinDeBenedetti/dataset-generator/commit/1287eab96ab9e7d7a62f15cfa5484be7e2499dbc))
* correct the import of the GenerateDataset component in HomeView ([c4ecf6c](https://github.com/KevinDeBenedetti/dataset-generator/commit/c4ecf6c810dc59250377051550a2e537b10e4cc5))
* delte AboutView.vue ([10ff073](https://github.com/KevinDeBenedetti/dataset-generator/commit/10ff073942820318df0abe76475d05e1707201f7))
* enhance error handling in dataset generation and cleaning processes ([f7c4ce4](https://github.com/KevinDeBenedetti/dataset-generator/commit/f7c4ce4836b883105d8d71de8deaaf20f54edf55))
* format response data in create_dataset_for_url and update package.json scripts ([bc0ee7c](https://github.com/KevinDeBenedetti/dataset-generator/commit/bc0ee7c6bfa896e5931a4a622fe0b1afeb6fbd12))
* husky config ([5357c5e](https://github.com/KevinDeBenedetti/dataset-generator/commit/5357c5e9062d408c7d654aede81582583b9e892b))
* husky config ([df37488](https://github.com/KevinDeBenedetti/dataset-generator/commit/df3748800530d4d42575b6d5d519ca99c9d51583))
* improve husky precommit ([6586375](https://github.com/KevinDeBenedetti/dataset-generator/commit/6586375ace24369c618aa566511ff59e40e64bd9))
* refactor QASource model and update dataset_id handling in QAService ([539f666](https://github.com/KevinDeBenedetti/dataset-generator/commit/539f666f57b256d2ef60564d65d7c73412fea066))
* remove link to About page from navigation ([a0c04bf](https://github.com/KevinDeBenedetti/dataset-generator/commit/a0c04bf9fc0a710ae8dc6dee406e6ced38cc8a93))
* ruff config in husky ([3250435](https://github.com/KevinDeBenedetti/dataset-generator/commit/325043598a05abaf149b4e90a79ec5b178aeef90))
* success message husky pre commit ([e0c18f1](https://github.com/KevinDeBenedetti/dataset-generator/commit/e0c18f1d6968e691832a47354515e87bd2d5331c))
* update .gitignore to ignore datasets directory and refactor import paths in main.py ([c35364a](https://github.com/KevinDeBenedetti/dataset-generator/commit/c35364af8b5b4805390cd3629042f2b9faddc9ea))
* update .vscode/settings.json ([d335f1c](https://github.com/KevinDeBenedetti/dataset-generator/commit/d335f1c53a9a7397227bc79f4d75b23a78c9cd76))
* update app/schemas/dataset.py ([70a0b96](https://github.com/KevinDeBenedetti/dataset-generator/commit/70a0b96e0dca10acc0ebd07ed68835b56adabee5))
* update app/schemas/dataset.py ([1cc8f0f](https://github.com/KevinDeBenedetti/dataset-generator/commit/1cc8f0f6cabbdd98c1464b4f967fc600a389ddd2))
* update app/schemas/dataset.py ([fa785e7](https://github.com/KevinDeBenedetti/dataset-generator/commit/fa785e7d7a79a6cbc0ce5bd319b83f6a7782daa2))
* update app/utils/config.py ([b4ba984](https://github.com/KevinDeBenedetti/dataset-generator/commit/b4ba9840ef20b184fa9ce435e9f2cd00d847cc4e))
* update apps/client/index.html ([3e9387d](https://github.com/KevinDeBenedetti/dataset-generator/commit/3e9387d715edcd9fb2a532aa5f231750a009ead8))
* update apps/client/src/components/ui/button/Button.vue ([884a798](https://github.com/KevinDeBenedetti/dataset-generator/commit/884a7981bc358fe232347181ce806d64583ad1e0))
* update apps/client/src/stores/dataset.ts ([c2965dd](https://github.com/KevinDeBenedetti/dataset-generator/commit/c2965ddc508027ffc79dbc6ff523cb2d58b41801))
* update apps/client/src/stores/dataset.ts ([649e786](https://github.com/KevinDeBenedetti/dataset-generator/commit/649e78688e361c3d86e6f8689f3444b7f5852dad))
* update clean target to remove datasets.db and ensure start target depends on clean ([1555a33](https://github.com/KevinDeBenedetti/dataset-generator/commit/1555a33696dadddf776784faeb0ed999b153d45b))
* update dependencies ([6566106](https://github.com/KevinDeBenedetti/dataset-generator/commit/6566106897c79e3870231a40a8e01e0dd363cb05))
* update environment variables and improve dataset processing logic ([af52f49](https://github.com/KevinDeBenedetti/dataset-generator/commit/af52f49a82e958a0c0de7d44446a74f3aa50daeb))
* update main.py ([0514a78](https://github.com/KevinDeBenedetti/dataset-generator/commit/0514a7866213be0fe6561c8e524c4ebc540251b7))
* update Makefile ([d334e1c](https://github.com/KevinDeBenedetti/dataset-generator/commit/d334e1c9121f7810205656e30c340fe76a5e4bca))
* update mime package to version 4.1.0 and add ruff as a development dependency ([394f286](https://github.com/KevinDeBenedetti/dataset-generator/commit/394f28652d73cc408cb61b01f9fe9fb77137b6f0))
* update nypm version to 0.6.2 in pnpm-lock.yaml; adjust Dockerfile to copy specific directories ([146c7d2](https://github.com/KevinDeBenedetti/dataset-generator/commit/146c7d2d0461de1717ac3305b37205ae562d23b6))
* update openai package version to 1.107.3 and adjust related URLs ([31a50cc](https://github.com/KevinDeBenedetti/dataset-generator/commit/31a50ccd96cbafe084dfbc35a2d8cbf8a750c4b5))
* update package manager version to pnpm@10.15.1 in package.json files ([5b71774](https://github.com/KevinDeBenedetti/dataset-generator/commit/5b71774a501d43a189e61f206df4930309e472fa))
* update pre-commit permissions and enhance clean target in Makefile ([6b2245b](https://github.com/KevinDeBenedetti/dataset-generator/commit/6b2245b2eba9c62c82b4c425b92f95ed788c2c22))
* update Python interpreter path to use python3; add OpenAPI TypeScript configuration and scripts to package.json ([c645db2](https://github.com/KevinDeBenedetti/dataset-generator/commit/c645db28ebfb95cb2c7cc9a8b8153f98beac2587))
