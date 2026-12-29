---
kind: readme
domain: none
status: current
---

# Export tests

`test_own_look_export.py` exercises the production checker and Astro exporter against synthetic
own-look input, without copying fonts on its behalf. It verifies all original font/licence
bytes and invokes `frontend/tests/features/export/own-look-browser.mjs` for offline prefixed
pages and not-found, local loading and owner header/colour settings. Executed and passed.

| Entry | Purpose |
|---|---|
| `picture_first_fixture.py` | Synthetic Picture First export data |
| `test_own_look_export.py` | Production own-look export and original local assets |
| `test_picture_first_export.py` | Strict drawing failures and production static export |
| `test_picture_first.py` | Picture First route/export boundary |
| `test_design_settings.py` | Settings snapshot transport |
| `test_diagnostic_boundaries.py` | Structured checker failure boundaries |
| `test_static_export_src.py` | Export source staging |
| `test_snapshot.py` | Snapshot files |
| `test_preflight.py` | Export readiness |
| `test_manifest.py` | Artifact manifests |
| `test_media_sizes.py` | Media sizing |
| `test_redirects.py` | Redirect preservation |
| `test_repo.py` | Repository shaping |
| `test_replace_tree.py` | Artifact replacement |
| `test_local_demo.py` | Private demo builds |
| `test_connection.py` | Publish connections |
| `test_publish.py` | Build and publish to a disposable local remote; clone its published main branch and check the files and original image bytes |
| `test_publish_cname.py` | Domain artifacts |
| `test_publish_endpoint.py` | Publish API |
| `test_publisher.py` | Publisher behavior |
