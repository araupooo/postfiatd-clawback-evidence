# Postfiatd Clawback evidence pack

Clawback transactor rules at a pinned commit: transaction
format and feature gate, IOU and MPT preflight (holder
encoding, XRP rejection, amount bounds), preclaim
(allow-clawback and NoFreeze flags, trust-line existence
and balance-sign order, pseudo/AMM holder rejection, MPT
issuance and issuer checks, freeze/auth-ignored balance
queries), capped apply via rippleCredit, and the
AccountSet rules for enabling clawback (empty owner
directory, NoFreeze mutual exclusion, one-way flag).
Evidence: `evidence/2026-12-24-clawback/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in
CI). CI: harness, upstream pin, manifest, tamper
detection, clean clone; separate tamper-abort
expected-failure workflow. `ci-evidence.md` at the
repository root archives the verification evidence for
this pack: harness result and digest, manifest and
tamper checks, and clean-clone evidence.
