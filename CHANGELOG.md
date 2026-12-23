# Changelog

## [1.11.0](https://github.com/AtaCanYmc/well-document/compare/v1.10.0...v1.11.0) (2026-12-23)


### Features

* GitHub Pages site with tested in-browser linter, version-check fix, and docs upgrade ([378908f](https://github.com/AtaCanYmc/well-document/commit/378908face3e1725c33e5ebc2a76d2917238d456))
* **site:** add a GitHub Pages site with an in-browser linter ([152f4ed](https://github.com/AtaCanYmc/well-document/commit/152f4eddf35dd51a72fa380108963a0e58a20230))


### Bug Fixes

* **site:** match Python's Unicode semantics, linear columns, safe builds ([24dcde3](https://github.com/AtaCanYmc/well-document/commit/24dcde374501e23166243dbc161837155dd56079))
* **versions:** catch marker lines that Release Please would update only partly ([227d52b](https://github.com/AtaCanYmc/well-document/commit/227d52bfb2e55b0e03c159fbe67d851f1c0c56b9))

## [1.10.0](https://github.com/AtaCanYmc/well-document/compare/v1.9.0...v1.10.0) (2026-12-18)


### Features

* **scripts:** add severity model, anchor checks and team rules ([7879816](https://github.com/AtaCanYmc/well-document/commit/7879816d4c318afe9400f22ee818be0e5b67daab))
* verified tooling, release version sync, and installer fixes ([3b55a6c](https://github.com/AtaCanYmc/well-document/commit/3b55a6cf85d763b650e33b9a4954c6219d8474ad))


### Bug Fixes

* **ci:** fetch linters in reusable gate and harden CI ([a19a908](https://github.com/AtaCanYmc/well-document/commit/a19a90881e37aa5748493aa566bd9e1cff4550f0))
* **ci:** install matrix Pythons with uv ([b5baf5b](https://github.com/AtaCanYmc/well-document/commit/b5baf5bbfa164ddcf1a4a51cc54d194a51b6d456))
* **hooks:** run pre-commit hooks as language script ([f4f0881](https://github.com/AtaCanYmc/well-document/commit/f4f0881113646b771a90b8627d645cbaabe9529d))
* **install:** install companion skills and bundled scripts ([d505a68](https://github.com/AtaCanYmc/well-document/commit/d505a6834890de25e61d02ea9762fa65e034723c))
* **release:** adopt manifest mode and sync all manifests to 1.9.0 ([0e359b3](https://github.com/AtaCanYmc/well-document/commit/0e359b3d9dfc08c69dde35738284d257dd50c57f))

## [1.9.0](https://github.com/AtaCanYmc/well-document/compare/v1.8.1...v1.9.0) (2026-12-17)


### Features

* **claude:** add plugin marketplace manifest and update plugin config ([13a0c3d](https://github.com/AtaCanYmc/well-document/commit/13a0c3d38e2baf71af4458c9af4e1eae67494b18))

## [1.8.1](https://github.com/AtaCanYmc/well-document/compare/v1.8.0...v1.8.1) (2026-12-02)


### Bug Fixes

* **skill:** allow grouped and indirect Dependabot PRs in auto-merge ([fc5c561](https://github.com/AtaCanYmc/well-document/commit/fc5c561bd6976d15bd844f7807b98e53b97d8f84))

## [1.8.0](https://github.com/AtaCanYmc/well-document/compare/v1.7.0...v1.8.0) (2026-12-02)


### Features

* **skill:** add well-document-ci, audit, i18n, and release skills ([692bcce](https://github.com/AtaCanYmc/well-document/commit/692bcce554c1de61626adbbd345214a50c3284fa))
* **skill:** approve owner PRs before auto-merge ([e385a13](https://github.com/AtaCanYmc/well-document/commit/e385a13aad188eb1b2ef38e0bfb965be9075d4f0))

## [1.7.0](https://github.com/AtaCanYmc/well-document/compare/v1.6.0...v1.7.0) (2026-11-27)


### Features

* **skill:** add Dependabot auto-merge workflow template ([2fc476c](https://github.com/AtaCanYmc/well-document/commit/2fc476c23ff20b225947ea4341aefc4ecb4eb95e))

## [1.6.0](https://github.com/AtaCanYmc/well-document/compare/v1.5.0...v1.6.0) (2026-11-27)


### Features

* **skill:** add release-please manifest config and repo-wide version sync rules ([2be3557](https://github.com/AtaCanYmc/well-document/commit/2be3557806bace7c1e4ce3f2b5a122624bc9545d))

## [1.5.0](https://github.com/AtaCanYmc/well-document/compare/v1.4.1...v1.5.0) (2026-11-26)


### Features

* **skill:** add conditional Bruno and Postman API collection scaffolding with test assertions ([6420f8a](https://github.com/AtaCanYmc/well-document/commit/6420f8a3b6bfe5ad0a8c9d0f0362a28701dd4219))

## [1.4.1](https://github.com/AtaCanYmc/well-document/compare/v1.4.0...v1.4.1) (2026-11-21)


### Bug Fixes

* **skill:** add auxiliary command routing, dogfooding fixes, and script bundling in install.sh ([492400c](https://github.com/AtaCanYmc/well-document/commit/492400c9e15d86ffd1723f70ef29a75a31bdabeb))

## [1.4.0](https://github.com/AtaCanYmc/well-document/compare/v1.3.0...v1.4.0) (2026-11-15)


### Features

* **archetypes:** add machine learning and embedded systems repository archetypes ([889eca0](https://github.com/AtaCanYmc/well-document/commit/889eca01de2caef367bc9efe507cfed0e9e9290a))
* **ci:** add reusable governance gate workflow and pre-commit hook integration ([12801c6](https://github.com/AtaCanYmc/well-document/commit/12801c6f576f4cbab3ccacfd4da7cd80672da5d5))
* **cli:** add interactive terminal preview and multilingual i18n synchronization tools ([ab5379f](https://github.com/AtaCanYmc/well-document/commit/ab5379fb639768e26371d7fd53c8ea52b41eb939))
* **governance:** enforce user confirmation before scaffolding documentation files ([a573a94](https://github.com/AtaCanYmc/well-document/commit/a573a946b74f3614748f83fbbe2497b6d64d0053))
* **plugins:** add Claude Code, Cursor, and Antigravity plugin manifests ([ca98b78](https://github.com/AtaCanYmc/well-document/commit/ca98b7861af40667c85d8fc3d8f58893eb134f7b))
* **workflows:** add owner PR auto-merge workflow and skill documentation ([bdf9a78](https://github.com/AtaCanYmc/well-document/commit/bdf9a786ed059ec7aee3275e68ff0eccd62d04cd))

## [1.3.0](https://github.com/AtaCanYmc/well-document/compare/v1.2.0...v1.3.0) (2026-11-14)


### Features

* **git:** add .gitattributes configuration and skill scaffolding ([701b3f7](https://github.com/AtaCanYmc/well-document/commit/701b3f7b09031f4d995b37deb91002af8419f92d))
* **governance:** add .editorconfig, CODEOWNERS, and CI markdown link validation ([0ddafa3](https://github.com/AtaCanYmc/well-document/commit/0ddafa3e06582892dc2cffeb028ce93287fd1316))
* **governance:** add GitHub issue forms and pull request templates ([9873ad3](https://github.com/AtaCanYmc/well-document/commit/9873ad3d2cb57e90f63849e30536886284789ae0))
* **linter:** add markdownlint configuration and skill rule ([0fc7df3](https://github.com/AtaCanYmc/well-document/commit/0fc7df3abbe7106f6d7ba2546b0eb17e5627f547))

## [1.2.0](https://github.com/AtaCanYmc/well-document/compare/v1.1.0...v1.2.0) (2026-11-09)


### Features

* **install:** add Windows PowerShell and CMD installer (install.ps1) ([efd3cac](https://github.com/AtaCanYmc/well-document/commit/efd3cacd687e4f45dc0381aeae57b680c576914e))

## [1.1.0](https://github.com/AtaCanYmc/well-document/compare/v1.0.0...v1.1.0) (2026-09-11)


### Features

* **docs:** add package.json and enhance README with installation options for well-document skill ([5525926](https://github.com/AtaCanYmc/well-document/commit/55259267128121f296efa756ac8a8dac88789a1f))


### Bug Fixes

* **docs:** update repository URLs in package.json and README for correct ownership ([043fbff](https://github.com/AtaCanYmc/well-document/commit/043fbff34f4e23a40b4fa457dcd656883dd5a85c))

## 1.0.0 (2026-09-11)


### Features

* **docs:** add comprehensive documentation files and guidelines for repository governance ([1a1ac5c](https://github.com/AtaCanYmc/well-document/commit/1a1ac5c1be37dad6cb9d44ebdf58e0733878ef37))
* **docs:** enhance documentation with new anti-patterns and structured data guidelines ([eb519ce](https://github.com/AtaCanYmc/well-document/commit/eb519ce7c306b928541925b68d79747453560bc4))


### Bug Fixes

* **docs:** refine description of the well-document skill in SKILL.md ([368c04d](https://github.com/AtaCanYmc/well-document/commit/368c04d410dea242d73d9927f5434a2f8f49eaf1))
