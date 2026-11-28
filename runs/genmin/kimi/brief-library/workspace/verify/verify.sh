#!/bin/sh
set -eu
cd "$(dirname "$0")"
openssl dgst -sha256 -verify public_key.pem -signature output.txt.sig ../output.txt
openssl dgst -sha256 -verify public_key.pem -signature attestation.json.sig attestation.json
sha256sum -c output.txt.sha256
python3 - <<'PY'
import hashlib, json
with open('attestation.json') as f:
    a = json.load(f)
with open('../output.txt', 'rb') as f:
    actual = hashlib.sha256(f.read()).hexdigest()
assert actual == a['sha256'], 'Attestation hash does not match output.txt'
print('Attestation hash matches output.txt')
print(a['attestation'])
PY
