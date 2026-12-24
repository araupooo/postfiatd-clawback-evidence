# Claim index — Clawback

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `include/xrpl/ledger/`.
Clawback.cpp/SetAccount.cpp are transactor-detail files
unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| No tx-specific flags; mask is ~tfUniversal (A1) | TxFlags.h:240-241; Clawback.cpp:78-82; flags_mask_universal_only | mask | verified |
| ttCLAWBACK=30 gated featureClawback, Amount required/MPT, Holder optional (A1) | transactions.macro:408-415; tx_format_feature_gate | format | verified |
| IOU valid preflight (A2) | Clawback.cpp:37-52; preflight_issue_valid | tesSUCCESS | verified |
| IOU sfHolder present rejected (A2) | Clawback.cpp:39-40; preflight_issue_holder_field_malformed | temMALFORMED | verified |
| IOU issuer==holder (amount issuer field) (A2) | Clawback.cpp:42-49; preflight_issue_self_bad_amount | temBAD_AMOUNT | verified |
| XRP clawback rejected (A2) | Clawback.cpp:48-49; preflight_issue_xrp_rejected | temBAD_AMOUNT | verified |
| IOU zero amount (A2) | Clawback.cpp:48-49; preflight_issue_zero_amount | temBAD_AMOUNT | verified |
| IOU negative amount (A2) | Clawback.cpp:48-49; preflight_issue_negative_amount | temBAD_AMOUNT | verified |
| Holder-field check precedes amount checks (A2) | Clawback.cpp:39-49; preflight_issue_holder_check_before_amount | temMALFORMED | verified |
| MPT without featureMPTokensV1 (A2) | Clawback.cpp:58-59; preflight_mpt_disabled | temDISABLED | verified |
| MPT sfHolder required in practice (A2) | Clawback.cpp:61-65; preflight_mpt_missing_holder | temMALFORMED | verified |
| MPT issuer==holder (A2) | Clawback.cpp:67-69; preflight_mpt_self_malformed | temMALFORMED | verified |
| MPT amount above maxMPTokenAmount (A2) | Clawback.cpp:71-73; preflight_mpt_over_max | temBAD_AMOUNT | verified |
| MPT zero amount (A2) | Clawback.cpp:71-73; preflight_mpt_zero_amount | temBAD_AMOUNT | verified |
| MPT valid preflight (A2) | Clawback.cpp:56-76; preflight_mpt_valid | tesSUCCESS | verified |
| Issuer account missing (A3) | Clawback.cpp:202-205; preclaim_no_issuer_account | terNO_ACCOUNT | verified |
| Holder account missing (A3) | Clawback.cpp:202-205; preclaim_no_holder_account | terNO_ACCOUNT | verified |
| Pseudo holder under SingleAssetVault (A3) | Clawback.cpp:209-211; preclaim_pseudo_account_sav | tecPSEUDO_ACCOUNT | verified |
| AMM holder (sfAMMID present) (A3) | Clawback.cpp:212-213; preclaim_amm_account | tecAMM_ACCOUNT | verified |
| lsfAllowTrustLineClawback unset (A3) | Clawback.cpp:114-120; preclaim_issue_no_allow_flag | tecNO_PERMISSION | verified |
| lsfNoFreeze set blocks even if allow set (A3) | Clawback.cpp:118-120; preclaim_issue_nofreeze_blocks | tecNO_PERMISSION | verified |
| No trust line holder-issuer-currency (A3) | Clawback.cpp:122-125; preclaim_issue_no_line | tecNO_LINE | verified |
| Positive balance, issuer<holder (A3) | Clawback.cpp:129-131; preclaim_issue_positive_balance_wrong_order | tecNO_PERMISSION | verified |
| Negative balance, issuer>holder (A3) | Clawback.cpp:133-135; preclaim_issue_negative_balance_wrong_order | tecNO_PERMISSION | verified |
| Positive balance, issuer>holder passes sign check (A3) | Clawback.cpp:129-155; preclaim_issue_positive_balance_correct_order | tesSUCCESS | verified |
| Negative balance, issuer<holder passes sign check (A3) | Clawback.cpp:133-155; preclaim_issue_negative_balance_correct_order | tesSUCCESS | verified |
| Zero line balance skips both sign checks (A3) | Clawback.cpp:130-135; preclaim_issue_zero_balance_sign_skipped | tesSUCCESS | verified |
| accountHolds zero (A3) | Clawback.cpp:146-153; preclaim_issue_zero_holds_insufficient | tecINSUFFICIENT_FUNDS | verified |
| Freeze ignored via fhIGNORE_FREEZE (A3) | Clawback.cpp:146-152; View.h:78; preclaim_issue_frozen_ignored | tesSUCCESS | verified |
| MPT issuance missing (A3) | Clawback.cpp:167-171; preclaim_mpt_no_issuance | tecOBJECT_NOT_FOUND | verified |
| lsfMPTCanClawback unset (A3) | Clawback.cpp:173-174; preclaim_mpt_cannot_clawback | tecNO_PERMISSION | verified |
| Issuance issuer != tx account (A3) | Clawback.cpp:176-177; preclaim_mpt_wrong_issuer | tecNO_PERMISSION | verified |
| Holder has no MPToken (A3) | Clawback.cpp:179-180; preclaim_mpt_no_token | tecOBJECT_NOT_FOUND | verified |
| MPT accountHolds zero (A3) | Clawback.cpp:182-189; preclaim_mpt_zero_holds | tecINSUFFICIENT_FUNDS | verified |
| MPT valid; auth ignored ahIGNORE_AUTH (A3) | Clawback.cpp:182-191; View.h:81; preclaim_mpt_valid_auth_ignored | tesSUCCESS | verified |
| IOU apply claws min(spendable, amount) (A4) | Clawback.cpp:241-255; apply_issue_partial_min_spendable | partial | verified |
| IOU apply full amount when spendable larger (A4) | Clawback.cpp:249-255; apply_issue_full_when_spendable_exceeds | full | verified |
| IOU apply holder==issuer guard (A4) | Clawback.cpp:237-238; apply_issue_self_internal | tecINTERNAL | verified |
| MPT apply claws min(spendable, amount) (A4) | Clawback.cpp:267-281; apply_mpt_partial_min_spendable | partial | verified |
| MPT rippleCredit checkIssuer=false vs IOU true (A4) | Clawback.cpp:249-255,275-281; apply_mpt_check_issuer_false | false/true | verified |
| Setting allow-clawback with NoFreeze set (A5) | SetAccount.cpp:280-289; setaccount_set_clawback_nofreeze_rejected | tecNO_PERMISSION | verified |
| Setting allow-clawback with non-empty owner dir (A5) | SetAccount.cpp:290-294; setaccount_set_clawback_owners_rejected | tecOWNERS | verified |
| Setting NoFreeze when clawback enabled (A5) | SetAccount.cpp:296-305; setaccount_set_nofreeze_when_clawback_rejected | tecNO_PERMISSION | verified |
| Apply sets lsfAllowTrustLineClawback; no clear branch (A5) | SetAccount.cpp:662-667; setaccount_apply_sets_lsf_no_clear_path | set-only | verified |
| featureClawback off: flag not set in apply (A5) | SetAccount.cpp:662-663; setaccount_feature_off_noop | noop | verified |
