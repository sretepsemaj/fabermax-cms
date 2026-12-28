---
kind: readme
domain: none
status: current
---

# Script tests

See [backend tests](../../README.md). Import CLI tests use fake fetchers and disposable databases.

| File | Purpose |
|---|---|
| `test_import_squarespace_look.py` | Live/minimal-saved look-only and real drawing gate; header/page/store name sources, matched/unmatched/cleared logos, per-role printed and saved font decisions, shared versus menu-only layout containers, strict refusals and hand-edit/tenant preservation |
| `test_import_squarespace_look_compat.py` | Same-environment ordinary Python base/candidate imports; legacy reader/mapper compatibility and Picture First persisted results and image bytes for current and historical identities |
| `test_import_squarespace_shop.py` | Four shops, nine untitled gallery photos, Home doorways, every redirect, live/saved real drawing, checked/saved equality and refusal before mutation |
| `test_import_squarespace.py` | Source-led shop imports, including sites without settings, and artist-folder recipes |
| `test_import_squarespace_saved.py` | Saved-source acquisition and read-only behavior |
| `test_import_squarespace_picture_first.py` | Existing Picture First import results |
| `test_import_squarespace_picture_first_findings.py` | Omission and menu-place reports |
| `test_import_squarespace_picture_first_gate.py` | Actual checker and all-before-mutation failures |
| `test_import_squarespace_fidelity.py` | Description, layout and text fidelity |
| `test_import_squarespace_seo.py` | Checked and persisted search metadata |
| `test_admin_access.py` | Admin access script |
| `test_apply_site_content.py` | Drawable content application, invite substitution and tenant isolation |
| `test_copy_to_postgres.py` | Database copy |
| `test_create_admin_invite.py` | Admin invitations |
| `test_create_admin_user.py` | Admin users |
| `test_design_library.py` | Design library |
| `test_keep_picture_first_look.py` | DES-KEEP-1 dry run, explicit apply, tenant isolation, blocker refusal and idempotence |
| `test_env.py` | Environment setup |
| `test_make_picture_sizes.py` | Picture derivatives |
| `test_screenshot_site.py` | Screenshot script |
