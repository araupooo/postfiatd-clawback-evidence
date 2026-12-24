# Postfiatd Clawback evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

## A1. Transactor, format, and flags

[FAKTA] `ttCLAWBACK` is transaction type 30, delegatable,
gated by `featureClawback`, with `sfAmount` required and
MPT-supported and `sfHolder` optional
(`include/xrpl/protocol/detail/transactions.macro:408-415`).
The class derives from `Transactor` with `Normal`
consequences and declares `getFlagsMask`, `preflight`,
`preclaim`, and `doApply` (`Clawback.h:27-47`).
[FAKTA] There are no Clawback-specific transaction flags:
`tfClawbackMask = ~tfUniversal` (`TxFlags.h:240-241`) and
`getFlagsMask` returns exactly that (`Clawback.cpp:78-82`),
so only universal flags may be set.
[FAKTA] Two asset paths share the transactor: issued
currency (IOU, `Issue`) and multi-purpose tokens
(`MPTIssue`), dispatched by `std::visit` over the amount's
asset in preflight, preclaim, and apply
(`Clawback.cpp:84-94,215-220,284-290`).
[FAKTA] The account-set flag is
`asfAllowTrustLineClawback = 16` (`TxFlags.h:94`); the
ledger flag it sets is `lsfAllowTrustLineClawback =
0x80000000` (`LedgerFormats.h:150-151`). `lsfNoFreeze =
0x00200000` (`LedgerFormats.h:132`) and the MPT issuance
flag `lsfMPTCanClawback = 0x00000040`
(`LedgerFormats.h:189`) complete the flag set.

## A2. Preflight (malformed checks, in order)

[FAKTA] IOU path (`Clawback.cpp:37-52`): `sfHolder` must
be absent, else `temMALFORMED` (39-40) — for IOU the
holder is encoded in the amount's issuer field (42-46),
not in `sfHolder`. Then issuer == holder, an XRP amount,
or a non-positive amount each yield `temBAD_AMOUNT`
(48-49). [ANALISIS] XRP clawback is therefore rejected
in preflight; there is no native-asset clawback path.
[FAKTA] MPT path (`Clawback.cpp:56-76`):
`featureMPTokensV1` must be enabled, else `temDISABLED`
(58-59); `sfHolder` must be present, else `temMALFORMED`
(61-65); issuer == holder is `temMALFORMED` (67-69);
amount above `maxMPTokenAmount` or non-positive is
`temBAD_AMOUNT` (71-73).
[ANALISIS] The two paths deliberately differ: IOU forbids
`sfHolder` and self-clawback is `temBAD_AMOUNT`, while
MPT requires `sfHolder` and self-clawback is
`temMALFORMED`. Branch order matters: the IOU holder-field
check runs before any amount check.

## A3. Preclaim (state checks, in order)

[FAKTA] Common (`Clawback.cpp:194-221`): issuer is
`sfAccount`; holder is the amount issuer for IOU or
`sfHolder` for MPT (197-200). Missing issuer or holder
account is `terNO_ACCOUNT` (202-205). A pseudo-account
holder under `featureSingleAssetVault` is
`tecPSEUDO_ACCOUNT` (209-211); otherwise a holder with
`sfAMMID` present is `tecAMM_ACCOUNT` (212-213) — AMM
pool clawback is a separate transactor.
[FAKTA] IOU (`Clawback.cpp:105-156`): if
`lsfAllowTrustLineClawback` is unset OR `lsfNoFreeze` is
set, `tecNO_PERMISSION` (114-120) — issuer-only in effect,
because only the issuing account can have set the flag on
itself (A5) and the amount's currency line is read
between holder and issuer. No trust line is `tecNO_LINE`
(122-125). Balance-sign/address-order checks follow: a
positive line balance with issuer < holder, or a negative
balance with issuer > holder, is `tecNO_PERMISSION`
(129-135); a zero balance skips both. Finally
`accountHolds(holder, currency, issuer, fhIGNORE_FREEZE)`
must be positive, else `tecINSUFFICIENT_FUNDS` (146-153).
[ANALISIS] Freeze state does not block clawback: the
holds query explicitly ignores freeze (151;
`View.h:78` defines `fhIGNORE_FREEZE`), and authorized
trust-line state is not consulted on the IOU path at all.
[FAKTA] MPT (`Clawback.cpp:158-192`): missing issuance
is `tecOBJECT_NOT_FOUND` (167-171); `lsfMPTCanClawback`
unset is `tecNO_PERMISSION` (173-174); issuance issuer
different from the transaction account is
`tecNO_PERMISSION` (176-177) — the explicit issuer-only
check. Missing holder MPToken is `tecOBJECT_NOT_FOUND`
(179-180). `accountHolds` with `fhIGNORE_FREEZE` and
`ahIGNORE_AUTH` must be positive, else
`tecINSUFFICIENT_FUNDS` (182-189; `View.h:81`).

## A4. Apply (doApply)

[FAKTA] IOU (`Clawback.cpp:227-256`): the amount's
issuer field is rewritten from holder to the real issuer
(231-236); holder == issuer is a defensive `tecINTERNAL`
(237-238). Spendable balance is re-read with
`accountHolds(..., fhIGNORE_FREEZE)` (241-247) and
`rippleCredit(holder, issuer, min(spendable, clawAmount),
checkIssuer=true)` moves the funds (249-255).
[FAKTA] MPT (`Clawback.cpp:258-282`) mirrors this with
`ahIGNORE_AUTH` added and `checkIssuer=false` (275-281).
[ANALISIS] Clawback is capped, not all-or-nothing:
requesting more than the holder's spendable balance claws
only the spendable part and still succeeds, provided
preclaim saw a positive balance. The trust-line/MPToken
balance decreases by the moved amount via `rippleCredit`
(dispatch at `View.h:897-901`); no owner-count or reserve
change is made by this transactor.

## A5. Enabling clawback (AccountSet interaction)

[FAKTA] Under `featureClawback`, setting
`asfAllowTrustLineClawback` is rejected with
`tecNO_PERMISSION` if `lsfNoFreeze` is already set, and
with `tecOWNERS` if the owner directory is non-empty
(`SetAccount.cpp:280-294`) — clawback must be enabled
before the account owns objects. Setting `asfNoFreeze`
while clawback is enabled is likewise `tecNO_PERMISSION`
(`SetAccount.cpp:296-305`): the two are mutually
exclusive in both directions.
[FAKTA] Apply sets `lsfAllowTrustLineClawback` only when
the feature is enabled and the set flag matches
(`SetAccount.cpp:662-667`); there is no corresponding
clear branch, so the flag is one-way at this commit.
[ANALISIS] Combined with the empty-owner-directory
requirement, an issuer cannot retroactively enable
clawback over existing trust lines, and cannot disable
it afterward — holder consent is structural, at line
creation time, not per-clawback.

## A6. Result-code summary

[FAKTA] Preflight: `temMALFORMED` (-299, `TER.h:87`),
`temBAD_AMOUNT`, `temDISABLED`. Preclaim: `terNO_ACCOUNT`,
`tecPSEUDO_ACCOUNT` (196), `tecAMM_ACCOUNT` (168),
`tecNO_PERMISSION` (139), `tecNO_LINE` (135),
`tecOBJECT_NOT_FOUND` (160), `tecINSUFFICIENT_FUNDS`
(159) (tec values `TER.h:301,305,325,326,334,362`).
Apply: `tesSUCCESS` with a capped move, or defensive
`tecINTERNAL`. AccountSet gating: `tecNO_PERMISSION`,
`tecOWNERS`.

## What this does not prove

[ANALISIS] The harness is a synthetic branch model: it
does not execute postfiatd, `accountHolds`, or
`rippleCredit`, and does not observe a ledger. Internal
arithmetic of `accountHolds` (locked/escrowed amounts,
deep-freeze interplay) and `rippleCredit` (line deletion
at zero balance, reserve release) is documented from call
sites only, not modelled. Amendment enablement
(`featureClawback`, `featureMPTokensV1`,
`featureSingleAssetVault`) on any live network is not
established; both branches are documented where they
differ. AMMClawback, VaultClawback, and
LoanBrokerCoverClawback are separate transactors and are
out of scope except where Clawback preclaim redirects to
them. Delegation (`Delegation::delegatable`) semantics
are not modelled.
