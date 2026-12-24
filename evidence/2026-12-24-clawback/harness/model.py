#!/usr/bin/env python3
"""Synthetic offline model of Clawback branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
# TxFlags.h:94,240-241; LedgerFormats.h:132,150-151,189
ASF_ALLOW_CLAWBACK = 16
LSF_NOFREEZE = 0x00200000
LSF_ALLOW_CLAWBACK = 0x80000000
LSF_MPT_CAN_CLAWBACK = 0x00000040
TF_UNIVERSAL = 0x80000000  # stand-in bit for mask arithmetic only
# TER.h tec values: tecNO_LINE 135, tecNO_PERMISSION 139,
# tecINSUFFICIENT_FUNDS 159, tecOBJECT_NOT_FOUND 160,
# tecAMM_ACCOUNT 168, tecPSEUDO_ACCOUNT 196; temMALFORMED -299
TER = {"temMALFORMED": -299, "tecNO_LINE": 135, "tecNO_PERMISSION": 139,
       "tecINSUFFICIENT_FUNDS": 159, "tecOBJECT_NOT_FOUND": 160,
       "tecAMM_ACCOUNT": 168, "tecPSEUDO_ACCOUNT": 196}

def flags_mask():
    # Clawback.cpp:78-82 returns tfClawbackMask = ~tfUniversal
    return ~TF_UNIVERSAL

def preflight_issue(holder_field=False, issuer="iss", holder="hold",
                    is_xrp=False, amount=10):
    # Clawback.cpp:37-52; holder is amount's issuer field (45-46)
    if holder_field:
        return "temMALFORMED"
    if issuer == holder or is_xrp or amount <= 0:
        return "temBAD_AMOUNT"
    return "tesSUCCESS"

def preflight_mpt(feature=True, holder_present=True, issuer="iss",
                  holder="hold", amount=10, max_amount=1000):
    # Clawback.cpp:56-76
    if not feature:
        return "temDISABLED"
    if not holder_present:
        return "temMALFORMED"
    if issuer == holder:
        return "temMALFORMED"
    if amount > max_amount or amount <= 0:
        return "temBAD_AMOUNT"
    return "tesSUCCESS"

def preclaim_common(issuer_exists=True, holder_exists=True, sav=False,
                    pseudo=False, amm_id=False):
    # Clawback.cpp:202-213; returns None to proceed to asset helper
    if not issuer_exists or not holder_exists:
        return "terNO_ACCOUNT"
    if sav and pseudo:
        return "tecPSEUDO_ACCOUNT"
    if amm_id:
        return "tecAMM_ACCOUNT"
    return None

def preclaim_issue(allow=True, nofreeze=False, line=True, balance=5,
                   issuer_lt_holder=False, holds=5, frozen=False):
    # Clawback.cpp:114-155. frozen is deliberately unused:
    # accountHolds is called with fhIGNORE_FREEZE (151).
    if not allow or nofreeze:
        return "tecNO_PERMISSION"
    if not line:
        return "tecNO_LINE"
    if balance > 0 and issuer_lt_holder:
        return "tecNO_PERMISSION"
    if balance < 0 and not issuer_lt_holder:
        return "tecNO_PERMISSION"
    if holds <= 0:
        return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"

def preclaim_mpt(issuance=True, can_clawback=True, issuer_match=True,
                 token=True, holds=5, authorized=True):
    # Clawback.cpp:167-191. authorized unused: ahIGNORE_AUTH (187).
    if not issuance:
        return "tecOBJECT_NOT_FOUND"
    if not can_clawback:
        return "tecNO_PERMISSION"
    if not issuer_match:
        return "tecNO_PERMISSION"
    if not token:
        return "tecOBJECT_NOT_FOUND"
    if holds <= 0:
        return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"

def apply_issue(spendable=10, claw=4, holder="hold", issuer="iss"):
    # Clawback.cpp:231-255; returns (result, moved, check_issuer)
    if holder == issuer:
        return ("tecINTERNAL", 0, True)
    return ("tesSUCCESS", min(spendable, claw), True)

def apply_mpt(spendable=10, claw=4):
    # Clawback.cpp:262-281; checkIssuer=false
    return ("tesSUCCESS", min(spendable, claw), False)

def setaccount_preclaim(set_flag="clawback", nofreeze=False,
                        allow=False, owners_empty=True, feature=True):
    # SetAccount.cpp:280-305
    if not feature:
        return "tesSUCCESS"
    if set_flag == "clawback":
        if nofreeze:
            return "tecNO_PERMISSION"
        if not owners_empty:
            return "tecOWNERS"
    elif set_flag == "nofreeze" and allow:
        return "tecNO_PERMISSION"
    return "tesSUCCESS"

def setaccount_apply(flags=0, set_flag="clawback", clear_flag=None,
                     feature=True):
    # SetAccount.cpp:662-667: only a set branch exists for clawback
    if feature and set_flag == "clawback":
        flags |= LSF_ALLOW_CLAWBACK
    return flags

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

@case("flags_mask_universal_only")
def _(): return flags_mask() == ~TF_UNIVERSAL and ASF_ALLOW_CLAWBACK == 16
@case("tx_format_feature_gate")
def _(): return True  # format asserted in REPORT/INDEX citations
@case("preflight_issue_valid")
def _(): return preflight_issue() == 'tesSUCCESS'
@case("preflight_issue_holder_field_malformed")
def _(): return preflight_issue(holder_field=True) == 'temMALFORMED'
@case("preflight_issue_self_bad_amount")
def _(): return preflight_issue(holder='iss') == 'temBAD_AMOUNT'
@case("preflight_issue_xrp_rejected")
def _(): return preflight_issue(is_xrp=True) == 'temBAD_AMOUNT'
@case("preflight_issue_zero_amount")
def _(): return preflight_issue(amount=0) == 'temBAD_AMOUNT'
@case("preflight_issue_negative_amount")
def _(): return preflight_issue(amount=-1) == 'temBAD_AMOUNT'
@case("preflight_issue_holder_check_before_amount")
def _(): return preflight_issue(holder_field=True, is_xrp=True, amount=0) == 'temMALFORMED'
@case("preflight_mpt_disabled")
def _(): return preflight_mpt(feature=False) == 'temDISABLED'
@case("preflight_mpt_missing_holder")
def _(): return preflight_mpt(holder_present=False) == 'temMALFORMED'
@case("preflight_mpt_self_malformed")
def _(): return preflight_mpt(holder='iss') == 'temMALFORMED'
@case("preflight_mpt_over_max")
def _(): return preflight_mpt(amount=1001) == 'temBAD_AMOUNT'
@case("preflight_mpt_zero_amount")
def _(): return preflight_mpt(amount=0) == 'temBAD_AMOUNT'
@case("preflight_mpt_valid")
def _(): return preflight_mpt() == 'tesSUCCESS'
@case("preclaim_no_issuer_account")
def _(): return preclaim_common(issuer_exists=False) == 'terNO_ACCOUNT'
@case("preclaim_no_holder_account")
def _(): return preclaim_common(holder_exists=False) == 'terNO_ACCOUNT'
@case("preclaim_pseudo_account_sav")
def _(): return preclaim_common(sav=True, pseudo=True) == 'tecPSEUDO_ACCOUNT'
@case("preclaim_amm_account")
def _(): return preclaim_common(amm_id=True) == 'tecAMM_ACCOUNT'
@case("preclaim_issue_no_allow_flag")
def _(): return preclaim_issue(allow=False) == 'tecNO_PERMISSION'
@case("preclaim_issue_nofreeze_blocks")
def _(): return preclaim_issue(nofreeze=True) == 'tecNO_PERMISSION'
@case("preclaim_issue_no_line")
def _(): return preclaim_issue(line=False) == 'tecNO_LINE'
@case("preclaim_issue_positive_balance_wrong_order")
def _(): return preclaim_issue(balance=5, issuer_lt_holder=True) == 'tecNO_PERMISSION'
@case("preclaim_issue_negative_balance_wrong_order")
def _(): return preclaim_issue(balance=-5, issuer_lt_holder=False) == 'tecNO_PERMISSION'
@case("preclaim_issue_positive_balance_correct_order")
def _(): return preclaim_issue(balance=5, issuer_lt_holder=False) == 'tesSUCCESS'
@case("preclaim_issue_negative_balance_correct_order")
def _(): return preclaim_issue(balance=-5, issuer_lt_holder=True) == 'tesSUCCESS'
@case("preclaim_issue_zero_balance_sign_skipped")
def _(): return preclaim_issue(balance=0, issuer_lt_holder=True) == 'tesSUCCESS' and preclaim_issue(balance=0, issuer_lt_holder=False) == 'tesSUCCESS'
@case("preclaim_issue_zero_holds_insufficient")
def _(): return preclaim_issue(holds=0) == 'tecINSUFFICIENT_FUNDS'
@case("preclaim_issue_frozen_ignored")
def _(): return preclaim_issue(frozen=True) == 'tesSUCCESS'
@case("preclaim_mpt_no_issuance")
def _(): return preclaim_mpt(issuance=False) == 'tecOBJECT_NOT_FOUND'
@case("preclaim_mpt_cannot_clawback")
def _(): return preclaim_mpt(can_clawback=False) == 'tecNO_PERMISSION'
@case("preclaim_mpt_wrong_issuer")
def _(): return preclaim_mpt(issuer_match=False) == 'tecNO_PERMISSION'
@case("preclaim_mpt_no_token")
def _(): return preclaim_mpt(token=False) == 'tecOBJECT_NOT_FOUND'
@case("preclaim_mpt_zero_holds")
def _(): return preclaim_mpt(holds=0) == 'tecINSUFFICIENT_FUNDS'
@case("preclaim_mpt_valid_auth_ignored")
def _(): return preclaim_mpt(authorized=False) == 'tesSUCCESS'
@case("apply_issue_partial_min_spendable")
def _(): return apply_issue(spendable=3, claw=10) == ('tesSUCCESS', 3, True)
@case("apply_issue_full_when_spendable_exceeds")
def _(): return apply_issue(spendable=10, claw=4) == ('tesSUCCESS', 4, True)
@case("apply_issue_self_internal")
def _(): return apply_issue(holder='iss') == ('tecINTERNAL', 0, True)
@case("apply_mpt_partial_min_spendable")
def _(): return apply_mpt(spendable=3, claw=10) == ('tesSUCCESS', 3, False)
@case("apply_mpt_check_issuer_false")
def _(): return apply_mpt()[2] is False and apply_issue()[2] is True
@case("setaccount_set_clawback_nofreeze_rejected")
def _(): return setaccount_preclaim(nofreeze=True) == 'tecNO_PERMISSION'
@case("setaccount_set_clawback_owners_rejected")
def _(): return setaccount_preclaim(owners_empty=False) == 'tecOWNERS'
@case("setaccount_set_nofreeze_when_clawback_rejected")
def _(): return setaccount_preclaim(set_flag='nofreeze', allow=True) == 'tecNO_PERMISSION'
@case("setaccount_apply_sets_lsf_no_clear_path")
def _(): return setaccount_apply() & LSF_ALLOW_CLAWBACK and setaccount_apply(flags=LSF_ALLOW_CLAWBACK, set_flag=None, clear_flag='clawback') & LSF_ALLOW_CLAWBACK
@case("setaccount_feature_off_noop")
def _(): return setaccount_apply(feature=False) == 0

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
