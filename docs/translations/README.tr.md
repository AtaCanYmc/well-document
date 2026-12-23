<div align="center">

<img src="../screenshots/banner.svg" alt="well-document banner" width="100%" />

# well-document

**Depo dokümantasyonunu doğrulanabilir, net ve AI-slop içermeyen biçimde tutan ajan yetenekleri ve yalnızca standart kütüphane kullanan denetleyiciler.**

[![CI](https://github.com/AtaCanYmc/well-document/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/AtaCanYmc/well-document?sort=semver)](../../CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](../../LICENSE)

[Web Sitesi](https://atacanymc.github.io/well-document/) · [Canlı Demo](https://atacanymc.github.io/well-document/#demo) · [Değişiklik Günlüğü](../../CHANGELOG.md)

[English](../../README.md) | **Türkçe**

</div>

---

## Genel Bakış

`well-document`, aynı kural setini paylaşan iki katmandan oluşur:

1. **Ajan yetenekleri.** Beş `SKILL.md` dosyası; Claude Code, Cursor, Codex, Gemini CLI ve Antigravity'ye kod tabanını incelemeyi, uygun dokümantasyon arketipini seçmeyi, yönetişim dosyaları önermeyi ve herhangi bir dosya yazmadan önce onayınızı beklemeyi öğretir.
2. **Deterministik denetleyiciler.** `scripts/` altındaki Python betikleri hem ajanın yazdıklarını hem de sonradan insanların yazdıklarını denetler: yasaklı moda kelimeler, doğrulanmamış iddialar, uzun tireler, emoji kalabalığı, kırık bağlantı ve çapalar, sürüm kayması ve çeviri uyumu. Yalnızca Python 3.8+ standart kütüphanesine ihtiyaç duyarlar ve yerelde, pre-commit içinde veya GitHub Actions üzerinde çalışırlar.

Ajan çıktısını altı kapıya göre kendisi puanlar, ardından denetleyicileri çalıştırır. Denetleyici sonucu öz puanlamanın önüne geçer; bir betik hata bildirirken belge geçemez.

```mermaid
flowchart LR
    U["You: well-document init"] --> S["Agent skill"]
    S --> P["Proposed files"]
    P -->|"approved"| W["Files written"]
    W --> L["scripts/ linters"]
    L -->|"findings"| S
    W --> C["Pre-commit and CI gate"]
    C --> L
```

---

## İçindekiler

- [Genel Bakış](#genel-bakış)
- [Hızlı Başlangıç](#hızlı-başlangıç)
- [Yetenekler](#yetenekler)
- [Kurulum](#kurulum)
  - [Her Yöntemin Kurduğu Bileşenler](#her-yöntemin-kurduğu-bileşenler)
  - [Seçenek 1: Skills CLI](#seçenek-1-skills-cli)
  - [Seçenek 2: Claude Code Eklenti Pazaryeri](#seçenek-2-claude-code-eklenti-pazaryeri)
  - [Seçenek 3: POSIX Kurulumu (macOS ve Linux)](#seçenek-3-posix-kurulumu-macos-ve-linux)
  - [Seçenek 4: PowerShell Kurulumu (Windows)](#seçenek-4-powershell-kurulumu-windows)
  - [Seçenek 5: Yerel Klondan Kurulum](#seçenek-5-yerel-klondan-kurulum)
  - [Ajan Yetenek Dizinleri](#ajan-yetenek-dizinleri)
  - [Güncelleme](#güncelleme)
- [Kullanım Senaryoları](#kullanım-senaryoları)
- [Denetleyiciler ve CI Entegrasyonu](#denetleyiciler-ve-ci-entegrasyonu)
- [Uyumluluk](#uyumluluk)
- [Proje Web Sitesi](#proje-web-sitesi)
- [Depo Mimarisi](#depo-mimarisi)
- [Sıkça Sorulan Sorular](#sıkça-sorulan-sorular)
- [Dokümantasyon](#dokümantasyon)
- [Lisans](#lisans)

---

## Hızlı Başlangıç

Yetenekleri ve denetleyicileri Claude Code için kurun, ardından bir depo içinde denetim isteyin:

```bash
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --claude
```

```text
/well-document-audit
```

Hiçbir şey kurmadan anti-slop denetleyicisinin neyi işaretlediğini görmek için Markdown metnini [tarayıcı demosuna](https://atacanymc.github.io/well-document/#demo) yapıştırın. Demo, `scripts/verify-anti-slop.py` ile aynı kural listelerini kullanır.

Denetleyicileri ajan olmadan, herhangi bir depoda doğrudan çalıştırın:

```bash
python3 ~/.claude/skills/well-document/scripts/verify-anti-slop.py README.md docs
python3 ~/.claude/skills/well-document/scripts/verify-grounding.py .
```

---

## Yetenekler

| Yetenek | Çağrı | Dosya yazar | Amaç |
| :--- | :--- | :---: | :--- |
| `well-document` | `well-document init`, `audit`, `polish <file>`, `preview <file>`, `i18n <action>`, `recipes` | Onaydan sonra | Arketip tespiti, yönetişim dosyası iskeleti ve belgeleri anti-slop kurallarına göre yeniden yazma. |
| `well-document-audit` | `/well-document-audit` | Hayır | Betik kanıtı içeren salt okunur puan kartı ve her biri dosya ile satır belirten en önemli üç düzeltme. |
| `well-document-ci` | `/well-document-ci` | Onaydan sonra | En az yetki ilkesiyle CI, Dependabot, otomatik birleştirme, Release Please ve pre-commit kurulumu. |
| `well-document-i18n` | `/well-document-i18n` | Onaydan sonra | `docs/translations/` dizinini `README.md` ile yapısal olarak uyumlu tutar. |
| `well-document-release` | `/well-document-release` | Yalnızca istendiğinde | Manifestolar arasındaki sürüm kaymasını bulur ve bir sonraki semver artışını öngörür. |

Yardımcı yetenekler kuralları `../well-document/` dizininden yükler; bu nedenle beşi yan yana kurulmalıdır. Aşağıdaki tüm yöntemler bunu sağlar.

---

## Kurulum

### Her Yöntemin Kurduğu Bileşenler

| Yöntem | 5 yetenek | `scripts/` denetleyicileri | Ajanlar |
| :--- | :---: | :---: | :--- |
| Skills CLI (`npx skills add`) | Evet | Hayır | CLI'nin desteklediği tüm ajanlar |
| Claude Code eklentisi | Evet | Evet, eklenti kök dizininde | Claude Code |
| `install.sh` / `install.ps1` | Evet | Evet, `well-document/scripts/` içinde | Claude Code, Cursor, Codex, Antigravity |
| Yerel klon + kurulum betiği | Evet | Evet | Kurulum betikleriyle aynı |

Denetleyiciler olmadan `preview` komutu ve yardımcı yetenekler elle yapılan kontrollere döner. Deterministik sonuç istiyorsanız kurulum betiklerinden birini kullanın ya da [yeniden kullanılabilir CI kapısını](#denetleyiciler-ve-ci-entegrasyonu) çağırın.

### Seçenek 1: Skills CLI

[Vercel `skills` CLI](https://github.com/vercel-labs/skills) aracını kullanır ve bu depodaki beş yeteneğin tamamını bulur:

```bash
# Current project, interactive agent selection
npx skills add AtaCanYmc/well-document

# User-level install for every detected agent
npx skills add AtaCanYmc/well-document -g

# Non-interactive, specific agents
npx skills add AtaCanYmc/well-document --agent claude-code cursor codex -y
```

### Seçenek 2: Claude Code Eklenti Pazaryeri

Claude Code içinde çalıştırın:

```text
# One step (Claude Code 2.1.275+)
/plugin install well-document --marketplace AtaCanYmc/well-document

# Or register the marketplace first, then install
/plugin marketplace add AtaCanYmc/well-document
/plugin install well-document@well-document
```

Eklenti `skills/` altındaki beş yeteneğin tamamını kaydeder.

### Seçenek 3: POSIX Kurulumu (macOS ve Linux)

`curl` ve `tar` ya da `git` gerektirir. Bayrak verilmezse `$HOME` altında zaten var olan tüm ajan dizinlerine kurar:

```bash
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# One agent, or all of them
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --claude
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --all
```

Bayraklar: `--claude`, `--cursor`, `--codex`, `--antigravity`, `--all` veya özel bir hedef yol. `--gemini`, `--antigravity` için bir takma addır; Gemini CLI'yi hedeflemez. `main` dışındaki bir daldan kurmak için `WELL_DOCUMENT_BRANCH` değişkenini ayarlayın.

### Seçenek 4: PowerShell Kurulumu (Windows)

```powershell
irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1 | iex

# One agent
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Claude
```

Anahtarlar: `-Claude`, `-Cursor`, `-Codex`, `-Antigravity` (takma ad `-Gemini`), `-All` veya özel bir hedef yol. CMD üzerinden çalıştırmak için komutun başına `powershell -ExecutionPolicy Bypass -Command "..."` ekleyin.

### Seçenek 5: Yerel Klondan Kurulum

Depoyu doğrudan bir yetenek dizinine klonlamayın. Depo kök dizininde `SKILL.md` bulunmadığından ajanlar onu yüklemez. Depoyu başka bir yere klonlayın ve kurulum betiğini klondan çalıştırın:

```bash
git clone --depth 1 https://github.com/AtaCanYmc/well-document.git ~/src/well-document
sh ~/src/well-document/install.sh --claude
```

Ana dizininiz yerine bir projeye kurmak için hedef yolu verin:

```bash
sh ~/src/well-document/install.sh .claude/skills/well-document
```

### Ajan Yetenek Dizinleri

Kurulum betikleri ilk sütundaki kullanıcı düzeyi yollara yazar. Ajanlar listelenen diğer konumları da okur.

| Ajan | Kurulum hedefi | Ayrıca okunan | Proje düzeyi | Kaynak |
| :--- | :--- | :--- | :--- | :--- |
| Claude Code | `~/.claude/skills/` | | `.claude/skills/` | Claude Code belgeleri |
| Codex | `~/.codex/skills/` (kullanımdan kalkıyor, hâlâ okunuyor) | `~/.agents/skills/` | `.agents/skills/`, `.codex/skills/` | `openai/codex` kaynak kodu |
| Gemini CLI | | `~/.gemini/skills/`, `~/.agents/skills/` | `.gemini/skills/`, `.agents/skills/` | `gemini-cli` belgeleri |
| Cursor | `~/.cursor/skills/` | | `.agents/skills/` | `skills` CLI 1.11 ajan tablosu |
| Antigravity | `~/.gemini/antigravity/skills/` | `~/.gemini/config/skills/` | `.agents/skills/` | `skills` CLI 1.11 ajan tablosu |

`skills` CLI, Antigravity için kurulum betiğinin yolu yerine `~/.gemini/config/skills/` dizinini hedefler. Kurulum betiğinden sonra Antigravity yetenekleri listelemiyorsa Seçenek 1'i kullanın.

### Güncelleme

```bash
# Skills CLI
npx skills update

# POSIX and PowerShell installers: rerun the install command
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# Local clone
git -C ~/src/well-document pull && sh ~/src/well-document/install.sh --claude

# Claude Code plugin, from a shell
claude plugin update well-document@well-document
```

Claude Code içinde `/plugin marketplace update well-document` pazaryerini yeniler, `/reload-plugins` ise güncellemeyi çalışan oturuma yükler.

---

## Kullanım Senaryoları

### Senaryo 1: Ham Bir Kod Tabanını Yapılandırma

> **İstem:** `"well-document init"`

Ajan manifestolarınızı (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod` ve diğerleri) okur, arketipi (CLI, kütüphane, servis, monorepo, ML veya gömülü) tespit eder ve aday dosyaları her biri için tek cümlelik gerekçeyle listeler. Yalnızca onayladığınız dosyaları yazar:

- Gerçek dosya ağacına dayanan ve çalıştırılabilir Hızlı Başlangıç içeren, arketipe özgü `README.md`
- Tespit edilen çalışma ortamları, IDE'ler ve gizli dosyalar için `.gitignore` kuralları
- Gizli bildirim kanalları ve yanıt süresi taahhüdü içeren `SECURITY.md`
- Conventional Commits ve PR kontrol listesi içeren `CONTRIBUTING.md`
- Bağımlılıkların lisanslarıyla uyumlu seçilen, gerçek yıl ve sahip bilgisi içeren `LICENSE`
- Gerçek kilometre taşlarına dayanan `ROADMAP.md`
- HTTP rotaları varsa, temizlenmiş değişkenler ve yanıt doğrulamaları içeren `bruno/` veya `postman/` API koleksiyonları

### Senaryo 2: Mevcut Dokümantasyonu Denetleme

> **İstem:** `"/well-document-audit"`

Denetleyicileri çalıştırır, altı kapıyı ([`slop-test.md`](../../skills/well-document/references/slop-test.md) içindeki `G1` ile `G6` arası) puanlar ve geçti, uyarı veya kaldı tablosu döndürür. Her satır bir dosya, satır veya komut çıktısı belirtir. Hiçbir dosya değişmez.

### Senaryo 3: Bir Belgeyi Sadeleştirme

> **İstem:** `"well-document polish README.md"`

Moda kelimeleri, abartılı emojileri, uzun tireleri ve depoda çalıştırılamayan komutları kaldırır. İnsanlar tarafından yazılmış mimari notları, alan uyarılarını ve lisans notlarını korur.

### Senaryo 4: Terminal Önizlemesi

> **İstem:** `"well-document preview README.md"`

Dosyayı ANSI biçimlendirmesiyle gösterir ve altı kapılı bir puan kartı yazdırır. Denetleyiciler `preview.py` ile aynı dizindeyse puan kartı onları kullanır; böylece sonuç CI ile aynı olur.

### Senaryo 5: Çok Dilli Senkronizasyon

> **İstem:** `"/well-document-i18n"`

Yeni bölümleri çevirir, kod bloklarını birebir kopyalar, göreli bağlantıları çevirinin dizin derinliğine göre yeniden yazar ve yapısal denetimi tekrar çalıştırır:

```bash
python3 scripts/sync-i18n.py --source README.md --target docs/translations/README.tr.md --lang tr --audit
```

### Senaryo 6: Sürüm Hazırlığı

> **İstem:** `"/well-document-release"`

`release-please-config.json` içinde kayıtlı her dosyayı `.release-please-manifest.json` ile karşılaştırır, kayıtlı olmayan sürüm alanlarını listeler ve son etiketten bu yana yapılan Conventional Commits kayıtlarından bir sonraki sürümü öngörür:

```bash
python3 scripts/check-versions.py
```

---

## Denetleyiciler ve CI Entegrasyonu

| Betik | Denetler | Başarısız olduğu durum |
| :--- | :--- | :--- |
| `verify-anti-slop.py` | Moda kelimeler, dolgu kelimeler, doğrulanmamış sosyal kanıt, uzun tireler, emojiler | Hatalar veya `--strict` ile uyarılar |
| `verify-grounding.py` | Göreli bağlantılar, görseller, referans bağlantıları, HTML `src`/`href`, başlık çapaları | Çözülemeyen her hedef veya çapa |
| `check-versions.py` | Release Please `extra-files` girdileri ile manifesto sürümü | Herhangi bir kayma veya geçersiz yapılandırma |
| `sync-i18n.py` | Çeviriler arasında başlık sayısı, kod bloğu sayısı ve kod bloğu içeriği | Herhangi bir yapısal uyumsuzluk |
| `preview.py` | Terminal görüntüleme ve altı kapılı puan kartı | Hiçbir zaman; bilgilendirme amaçlıdır |

Tüm denetleyiciler `--format json` seçeneğini kabul eder. `verify-anti-slop.py` ve `verify-grounding.py` ayrıca satır içi pull request açıklamaları için `--format github` seçeneğini kabul eder.

Yeniden kullanılabilir kapıyı herhangi bir depodan çağırın. Denetleyicileri kendisi indirir:

```yaml
jobs:
  docs:
    uses: AtaCanYmc/well-document/.github/workflows/well-document-gate.yml@v1.10.0  # x-release-please-version
    with:
      paths: "README.md docs"
      strict: false
```

Ya da kancaları `.pre-commit-config.yaml` dosyasına ekleyin:

```yaml
repos:
  - repo: https://github.com/AtaCanYmc/well-document
    rev: v1.10.0  # x-release-please-version
    hooks:
      - id: well-document-anti-slop
      - id: well-document-grounding
```

Yasaklı bir terimi bilerek alıntılamak için `<!-- well-document-ignore-line -->` kullanın ya da bloğu `<!-- well-document-disable -->` ve `<!-- well-document-enable -->` arasına alın. Ekibe özel ifadeleri `.well-document.json` dosyasına ekleyin. [Gelişmiş Tarifler](../recipes.md) tüm kapı girdilerini, önem düzeylerini ve çıkış kodlarını belgeler.

---

## Uyumluluk

Her satır, CI'ın her pull request'te çalıştırdığı denetimi listeler. Bu tablonun dışında kalan her şey test edilmemiştir.

| Bileşen | Gereksinim | CI'da test edilen |
| :--- | :--- | :--- |
| `scripts/` altındaki denetleyiciler | Python 3.8+ standart kütüphanesi | Ubuntu üzerinde Python 3.8, 3.11 ve 3.13 |
| `install.sh` | POSIX `sh`, ayrıca `curl` ve `tar` ya da `git` | `shellcheck` ve geçici bir `$HOME` dizinine kurulum |
| `install.ps1` | PowerShell | `windows-latest` üzerinde PowerShell 7 ile geçici bir profile kurulum |
| Yeniden kullanılabilir kapı | GitHub tarafından barındırılan Ubuntu çalıştırıcısı | Bu depoya karşı `--strict` kipinde çalışır |
| Web sitesi demosu | Unicode regex özellik kaçışlarını ve lookbehind desteğini sunan bir tarayıcı | Bulgular, Node.js 22 üzerinde Python denetleyicisiyle karşılaştırılır |

---

## Proje Web Sitesi

[atacanymc.github.io/well-document](https://atacanymc.github.io/well-document/) adresindeki site, `.github/workflows/pages.yml` tarafından `site/` dizininden üretilir. `site/build.py`, kural listelerini `scripts/verify-anti-slop.py` içinden `rules.json` dosyasına aktarır; böylece demo CLI'dan sapamaz. `tests/test_site.py`, iki motoru bu depodaki her Markdown dosyasında çalıştırır ve satır, sütun, önem derecesi, kural veya mesajda herhangi bir fark olursa başarısız olur.

Yerelde derleyip önizleyin:

```bash
python3 site/build.py _site
python3 -m http.server --directory _site 8000
```

---

## Depo Mimarisi

```text
.
├── .claude-plugin/                  # Claude Code plugin & marketplace manifests
├── .cursor-plugin/                  # Cursor plugin manifest
├── .github/
│   ├── ISSUE_TEMPLATE/              # Bug report & feature request forms
│   ├── PULL_REQUEST_TEMPLATE/       # Pull request checklist
│   ├── CODEOWNERS                   # Review assignment
│   ├── dependabot.yml               # Weekly dependency updates
│   └── workflows/
│       ├── ci.yml                   # Tests, installer smoke tests, version & translation checks
│       ├── owner-auto-merge.yml     # Auto-merge for repository owner PRs
│       ├── pages.yml                # Builds, tests, and deploys the website
│       ├── release-please.yml       # CHANGELOG and version bumps
│       └── well-document-gate.yml   # Reusable anti-slop, link & version gate
├── .pre-commit-hooks.yaml           # Pre-commit hooks (anti-slop, grounding, version sync)
├── .release-please-manifest.json    # Current released version (single source of truth)
├── release-please-config.json       # Release Please config with extra-files version sync
├── docs/
│   ├── example-usages.md            # Prompt examples for every skill
│   ├── recipes.md                   # Gate inputs, hooks, linter tuning, auto-merge
│   ├── screenshots/                 # Banner and visual asset guidelines
│   └── translations/                # Localized README mirrors
├── scripts/
│   ├── check-versions.py            # Version drift detector
│   ├── preview.py                   # Terminal preview & six-gate scorecard
│   ├── sync-i18n.py                 # Translation scaffolder & parity auditor
│   ├── verify-anti-slop.py          # Anti-slop linter
│   └── verify-grounding.py          # Link, image & anchor validator
├── site/                            # Website source, browser linter & build script
├── skills/
│   ├── well-document/               # Primary skill, references & scoped README
│   ├── well-document-audit/         # Read-only audit skill
│   ├── well-document-ci/            # CI & automation skill
│   ├── well-document-i18n/          # Translation sync skill
│   └── well-document-release/       # Release readiness skill
├── tests/                           # Stdlib unittest suite for scripts/ and site/
├── install.ps1                      # Windows installer
├── install.sh                       # POSIX installer
├── package.json                     # Skills CLI & npm package manifest
├── plugin.json                      # Antigravity & Gemini CLI plugin manifest
├── CHANGELOG.md                     # Release history
├── CONTRIBUTING.md                  # Contribution workflow & local checks
├── ROADMAP.md                       # Delivered and planned milestones
├── SECURITY.md                      # Vulnerability disclosure policy
└── LICENSE                          # MIT License
```

---

## Sıkça Sorulan Sorular

#### `well-document` kod veya telemetri verisi gönderir mi?
Yetenekler ve denetleyiciler ağ çağrısı yapmaz ve telemetri toplamaz. Ağ erişimi yalnızca siz seçtiğinizde gerçekleşir: kurulum betikleri ve Skills CLI bu depoyu GitHub'dan indirir, yeniden kullanılabilir CI kapısı ise depoyu `tooling_ref` sürümünde çeker. Her yetenekte olduğu gibi, ajanın okuduğu içerik ajanın kendi sağlayıcısına iletilir.

#### Bu araç Cookiecutter veya Yeoman'dan nasıl ayrılır?
Şablon üreticiler sabit dosyaları yeni bir projeye kopyalar. `well-document` mevcut bir kod tabanı üzerinde çalışır: ajan gerçek dosya ağacını ve manifestoları okur, denetleyiciler ise var olmayan dosya, çapa veya sürümlere atıfta bulunan dokümantasyonu reddeder.

#### Ekibimiz kendi yasaklı ifadelerini ekleyebilir mi?
Evet, iki düzeyde. CI ve pre-commit için depo kök dizinine `banned`, `discouraged` ve `allow` listelerini içeren bir `.well-document.json` dosyası ekleyin. `verify-anti-slop.py` bu dosyayı otomatik olarak yükler. Ajan davranışı için yeteneği fork edin ve `skills/well-document/references/anti-patterns.md` dosyasını düzenleyin. Ayrıntılar için [Gelişmiş Tarifler](../recipes.md#team-rules-file) belgesine bakın.

#### Denetleyici neden kural kataloğumdaki bir kelimeyi işaretledi?
Denetleyici alıntı ile kullanımı ayırt edemez. Bilinçli alıntıları `<!-- well-document-ignore-line -->` ya da bir disable/enable bloğu ile işaretleyin; bu depo `skills/well-document/references/anti-patterns.md` dosyasında bunu yapar.

---

## Dokümantasyon

- [Proje Web Sitesi](https://atacanymc.github.io/well-document/)
- [Örnek Kullanımlar](../example-usages.md)
- [Gelişmiş Tarifler](../recipes.md)
- [Yetenek Dağıtımı README](../../skills/well-document/README.md)
- [Katkı Rehberi](../../CONTRIBUTING.md)
- [Güvenlik Politikası](../../SECURITY.md)
- [Proje Yol Haritası](../../ROADMAP.md)
- [Sürüm Geçmişi (Changelog)](../../CHANGELOG.md)
- [İngilizce Orijinal (English)](../../README.md)

---

## Lisans

Bu proje MIT Lisansı ile lisanslanmıştır. Ayrıntılar için [LICENSE](../../LICENSE) dosyasına bakın.
