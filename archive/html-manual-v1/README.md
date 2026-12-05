# Archived manual HTML handbook (version 1)

Purpose: keep the history of the hand-written HTML handbook readable after the handbook became single-source React.

These files are the manual HTML handbook sources that `templates/html/src/build.py` assembled into `templates/html/ui-handbook.html` up to Core `1.9.0`. [Decision 0027](../../docs/decisions/0027-single-source-react-handbook-and-react-aria-headless-core.md) retired them on 2026-12-05: `templates/react` is now the single interactive source, and `npm run build:handbook` inside `templates/react` generates `templates/html/ui-handbook.html` with `vite-plugin-singlefile`.

The files are kept for reference only. Nothing builds or reads them, their relative paths no longer resolve from this folder, and they are not updated when `core/` changes. Do not add new samples here.
