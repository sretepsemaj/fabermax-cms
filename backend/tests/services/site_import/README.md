---
kind: readme
domain: none
status: current
---

# Site import service tests

Synthetic, network-denied sources; database tests use the disposable database from conftest.py.
See [test organization](../../README.md) and [importer requirements](../../../app/services/site_import/site-import.md).

| Entry | Purpose |
|---|---|
| `test_picture_first_shop.py` | Product sizes/prices, empty-shop provenance, aliases, title advice and hub precedence |
| `test_look_read.py` | Header bounds (a separate tagline in `#header` versus a page-wide wrapper), innermost title, content roles under nav tweaks, shorthand/longhand font cascade and importer lookalike targets against the packaged catalogue |
| `test_header_menu.py` | DES-MNU-1 saved-source import and persisted Home/other menu fields |
| `test_picture_first.py` | Source fidelity, exact address mapping and omission of picture and word choices through real import preparation |
| `test_fidelity_corrections.py` | Structural omissions, descriptions and long prose |
| `test_sentence_import.py` | Sentence-link mapping and real drawing |
| `test_fetch.py` | Acquisition boundaries |
| `test_html_blocks.py` | Classic HTML extraction |
| `test_preview.py` | Human summaries |
| `test_saved.py` | Re-reading a saved Picture First source, binary cache limits, and refusal of unsafe or missing indexed files |
| `test_workspace.py` | Import workspaces |
| `apply/` | Preparation, replace isolation, documents and visibility checks. `apply/test_writer.py` writes a real Picture First shop import and checks the persisted published pages, gallery parents and menu, product prices, stored files, replacement, documents, and the actual picture documents with the export checker. |
| `squarespace/` | Classic reader fixtures and tests |
| `cms_site/` | Copying a site already in FaberMax (IMP-CPY-1) |
| `colors/` | Source color extraction |
| `web/` | Address safety |
