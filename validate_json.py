import json
for p in ['.careops-security/presidio-reviewed-observatory.json', '.careops-security/source-security-reviewed.json', 'PUBLIC_SOURCE_FILES.json']:
    try:
        json.load(open(p))
        print(f"{p}: valid JSON")
    except Exception as e:
        print(f"{p}: INVALID: {e}")
