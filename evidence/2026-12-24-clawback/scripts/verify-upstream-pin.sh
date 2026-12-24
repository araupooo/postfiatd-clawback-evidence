#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "Clawback::preflight" src/xrpld/app/tx/detail/Clawback.cpp
grep -n "Clawback::preclaim" src/xrpld/app/tx/detail/Clawback.cpp
grep -n "Clawback::doApply" src/xrpld/app/tx/detail/Clawback.cpp
grep -n "tfClawbackMask" include/xrpl/protocol/TxFlags.h
grep -n "asfAllowTrustLineClawback          = 16" include/xrpl/protocol/TxFlags.h
grep -n "lsfAllowTrustLineClawback" include/xrpl/protocol/LedgerFormats.h
grep -n "tecNO_PERMISSION = 139" include/xrpl/protocol/TER.h
grep -n "featureClawback" include/xrpl/protocol/detail/transactions.macro
grep -n "fhIGNORE_FREEZE" include/xrpl/ledger/View.h
echo "UPSTREAM PIN CHECK PASS"
