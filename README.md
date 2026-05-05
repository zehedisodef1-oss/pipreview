# 🔍 pipreview

[![PyPI version](https://img.shields.io/pypi/v/pipreview.svg)](https://pypi.org/project/pipreview/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/zehedisodef1-oss/pipreview/actions/workflows/ci.yml/badge.svg)](https://github.com/zehedisodef1-oss/pipreview/actions/workflows/ci.yml)

**Inspect, compare and evaluate PyPI packages before you install them.**

Stop guessing which package to use. `pipreview` gives you instant visibility into any Python package — downloads, stars, health score, dependency tree, and alternatives — right from your terminal.

## ✨ Features

- **`check`** — Full package info: downloads, stars, last update, license, open issues
- **`compare`** — Side-by-side comparison with visual health bars
- **`deps`** — Dependency tree visualization (with sub-dependencies)
- **`health`** — Health score breakdown (maintenance, popularity, security)
- **`versions`** — All released versions at a glance
- **`alternatives`** — Discover alternative packages
- 🎨 Beautiful terminal output powered by [Rich](https://github.com/Textualize/rich)
- 🔑 Zero auth required — uses public PyPI + GitHub APIs

## 🚀 Install

```bash
pip install pipreview
```

Or from source:

```bash
git clone https://github.com/zehedisodef1-oss/pipreview.git
cd pipreview
pip install -e .
```

## 📖 Usage

### Check a package

```bash
pipreview check requests
```

```
              📦 requests
┌───────────────────┬──────────────────────────────────┐
│ Version           │ 2.31.0                           │
│ License           │ Apache 2.0                       │
│ GitHub Stars      │ ⭐ 50,231                        │
│ Downloads/week    │ 📥 38,421,503                    │
│ Last Update       │ 2023-05-22 (349 days ago)        │
│ Health Score      │ ██████████████████░░ 90/100      │
└───────────────────┴──────────────────────────────────┘
```

### Compare packages

```bash
pipreview compare requests httpx aiohttp
```

### View dependency tree

```bash
pipreview deps flask
```

```
📦 flask
├── 🟢 click
│   └── colorama
├── 🟢 itsdangerous
├── 🟢 Jinja2
│   └── MarkupSafe
├── 🟢 Werkzeug
└── 🟢 blinker
```

### Health check

```bash
pipreview health requests
```

```
  Maintenance      ████████████████░░░░ 32/40
  Popularity       ████████████████████ 35/35
  Security         ████████████████░░░░ 20/25
  TOTAL            ██████████████████░░ 87/100

  Verdict: ✅ Excellent — Production ready
```

### List versions

```bash
pipreview versions requests
```

### Find alternatives

```bash
pipreview alternatives requests
```

## 🆚 Comparison with alternatives

| Feature | pipreview | pipdeptree | pip-audit |
|---------|-----------|------------|-----------|
| Package info | ✅ | ❌ | ❌ |
| Compare packages | ✅ | ❌ | ❌ |
| Health score | ✅ | ❌ | ❌ |
| Dependency tree | ✅ | ✅ | ❌ |
| Alternatives finder | ✅ | ❌ | ❌ |
| Version listing | ✅ | ❌ | ❌ |
| No auth required | ✅ | ✅ | ✅ |
| Rich terminal UI | ✅ | ❌ | ❌ |

## 🛣️ Roadmap

- [ ] Security vulnerability check (OSV API)
- [ ] License compatibility checker
- [ ] `pipreview suggest "task description"` — AI-powered package suggestions
- [ ] Export reports to JSON/CSV
- [ ] Configurable health weights
- [ ] Package changelog viewer

## 📄 License

MIT © [zehedisodef1-oss](https://github.com/zehedisodef1-oss)
