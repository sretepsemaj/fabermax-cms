import json


def log(title):
    print(f"\n--- {title} ---")
    

def assert_ok(res):
    if res.status_code >= 400:
        print(f"❌ FAILED [{res.status_code}] {res.text}")
        return False
    print(f"✅ OK [{res.status_code}]")
    return True


def print_body(res):
    try:
        print(json.dumps(res.json(), indent=2, sort_keys=True))
    except Exception:
        print(res.text)


def print_schema(data, indent=0):
    pad = "  " * indent

    if isinstance(data, dict):
        for k, v in data.items():
            print(f"{pad}{k}: {type(v).__name__}")
            print_schema(v, indent + 1)

    elif isinstance(data, list) and data:
        print(f"{pad}[list of {type(data[0]).__name__}]")
        print_schema(data[0], indent + 1)