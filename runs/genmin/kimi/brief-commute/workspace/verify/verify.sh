#!/bin/sh
set -eu
cd "$(dirname "$0")"
(cd .. && sha256sum -c verify/output.txt.sha256)
openssl pkeyutl -verify -pubin -inkey public_key.pem -rawin -in ../output.txt -sigfile output.txt.sig
printf '%s\n' 'Verified: exact artifact matches the signed AI-origin provenance record.'
