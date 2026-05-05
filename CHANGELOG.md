# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-05-05

### Added
- `pipreview check <pkg>` — view package info: downloads, stars, last update, license, open issues
- `pipreview compare <pkg1> <pkg2> ...` — side-by-side package comparison with health bars
- `pipreview deps <pkg>` — dependency tree visualization
- `pipreview alternatives <pkg>` — discover alternative packages via libraries.io
- `pipreview health <pkg>` — detailed health score (maintenance, popularity, security)
- `pipreview versions <pkg>` — list all released versions
- Rich terminal output with colored tables, progress bars, and panels
- PyPI JSON API + GitHub API integration
- Zero external auth required
