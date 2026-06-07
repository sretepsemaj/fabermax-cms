# Admin Site Profile API Tests

These tests cover the saved-state admin `site_profile` endpoints.

Run the full flow from `backend/`:

```bash
python3 -m tests.api.admin.site_profile.site_profile_flow
```

Flow order:
1. Get original site profile
2. Post updated site profile
3. Get site profile after update
4. Verify public site profile reflects the admin update
5. Restore original site profile
