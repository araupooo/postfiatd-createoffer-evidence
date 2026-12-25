#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "CreateOffer::checkExtraFeatures" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::getFlagsMask" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::preflight" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::preclaim" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::checkAcceptAsset" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::flowCross" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::applyGuts" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "CreateOffer::doApply" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "temBAD_EXPIRATION" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "temREDUNDANT" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "tecUNFUNDED_OFFER" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "tecINSUF_RESERVE_OFFER" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "tecKILLED" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "ttOFFER_CREATE, 7" include/xrpl/protocol/detail/transactions.macro
grep -n "tfOfferCreateMask" include/xrpl/protocol/TxFlags.h
grep -n "ltOFFER, 0x006f" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "featurePermissionedDEX" src/xrpld/app/tx/detail/CreateOffer.cpp
grep -n "fixReducedOffersV1" src/xrpld/app/tx/detail/CreateOffer.cpp

echo "UPSTREAM PIN CHECK PASS"
