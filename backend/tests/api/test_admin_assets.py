#from cd backend run... python3 -m tests.api.test_admin_assets

import requests

from tests._helpers import log, assert_ok, print_body, print_schema

BASE = "http://localhost:4000"

session = requests.Session()


# 1. Login
log("LOGIN")
res = session.post(
    f"{BASE}/api/admin/auth/login",
    json={"username": "admin", "password": "password"},
)
assert_ok(res)
print_body(res)
login = res.json()
log("LOGIN SCHEMA")
print_schema(login)


# 2. Upload
log("UPLOAD")
with open("/Users/aaronjpeters/Desktop/banner_header_1600_1.jpg", "rb") as f:
    res = session.post(
        f"{BASE}/api/admin/assets/upload",
        files={
            "file": ("banner_header_1600_1.jpg", f, "image/jpeg")
        },
        data={
            "title": "Test Asset Script",
            "collection": "bracelets",
            "category": "cuffs",
            "asset_role": "gallery_image",
            "status": "published",
            "is_featured": "true",
        },
    )

assert_ok(res)
asset = res.json()
print_body(res)

file_key = asset["file_key"]


# 3. Admin List
log("ADMIN LIST")
res = session.get(f"{BASE}/api/admin/assets/")
assert_ok(res)
print_body(res)


# 4. Public List
log("PUBLIC LIST")
res = session.get(f"{BASE}/api/assets")
assert_ok(res)
print_body(res)


# 5. Save (update)
log("SAVE UPDATE")
res = session.post(
    f"{BASE}/api/admin/assets/{file_key}/save",
    data={
        "title": "Updated Title Script",
        "is_featured": "true",
        "tags": "script,test",
        "status": "published",
    },
)
assert_ok(res)
print_body(res)


# 6. Delete
log("DELETE")
res = session.delete(f"{BASE}/api/admin/assets/{file_key}")
assert_ok(res)
print_body(res)


# 7. Public After Delete
log("PUBLIC AFTER DELETE")
res = session.get(f"{BASE}/api/assets")
assert_ok(res)
print_body(res)
