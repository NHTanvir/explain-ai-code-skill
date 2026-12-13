# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [0.1.0] - 2026-12-13

### Added

- `explain-ai-code` skill with three modes: `explain`, `quiz` and `interview`.
- Scopes for uncommitted changes (default), `--staged`, `--since REF`, `--commits A..B` and `--files`.
- `scope.py`: changed files, line counts, language, test flag, new and removed symbols, new imports and capped hunks, with a note on what was trimmed. Falls back to a file list outside git.
- `symbols.py`: regex symbol finder for Python, JavaScript, TypeScript, Go, Rust, Java and PHP.
- `flashcards.py`: exports the Q&A section of an explain doc to an Anki-importable CSV.
- Doc template for `docs/explain/<date>-<slug>.md`.
- Claude Code plugin and marketplace manifests.
- FAQ pages and a comparison with rederive.
