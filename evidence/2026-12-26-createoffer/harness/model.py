#!/usr/bin/env python3
"""Synthetic branch model of CreateOffer (OfferCreate) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
extra-feature gate and flag mask in generic preflight, the transactor's own
preflight, its preclaim (account, freeze, funds, cancel sequence, expiry,
accept-asset, domain), the flowCross crossing entry point, and applyGuts /
doApply placement branches. Crossing outcomes are modelled at branch level
only: no order book, quality queue, or payment-flow internals are simulated.
Result strings are the TER names used by that source; one label
("format_rejected") is a modelling label for a path where the source
produces no TER at all, and is marked as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
TF_PASSIVE = 0x00010000
TF_IMMEDIATE_OR_CANCEL = 0x00020000
TF_FILL_OR_KILL = 0x00040000
TF_SELL = 0x00080000
TF_HYBRID = 0x00100000
TF_OFFER_CREATE_MASK = (
    ~(TF_UNIVERSAL | TF_PASSIVE | TF_IMMEDIATE_OR_CANCEL | TF_FILL_OR_KILL
      | TF_SELL | TF_HYBRID)) & 0xFFFFFFFF

# (field, style) in macro order.
TX_FIELDS = (
    ("sfTakerPays", "soeREQUIRED"),
    ("sfTakerGets", "soeREQUIRED"),
    ("sfExpiration", "soeOPTIONAL"),
    ("sfOfferSequence", "soeOPTIONAL"),
    ("sfDomainID", "soeOPTIONAL"),
)


def amount(native=False, value=100, currency="USD", issuer="issuer",
           legal=True):
    """Synthetic amount descriptor; native amounts carry no issuer."""
    if native:
        currency, issuer = "XRP", ""
    return {"native": native, "value": value, "currency": currency,
            "issuer": issuer, "legal": legal}


XRP = amount(native=True, value=100)
USD = amount(value=50, currency="USD", issuer="issuerA")
EUR = amount(value=50, currency="EUR", issuer="issuerB")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def extra_features(domain_present, permissioned_dex):
    """CreateOffer::checkExtraFeatures; False maps to temDISABLED."""
    if domain_present and not permissioned_dex:
        return False
    return True


def flags_mask(permissioned_dex):
    if permissioned_dex:
        return TF_OFFER_CREATE_MASK
    return TF_OFFER_CREATE_MASK | TF_HYBRID


def flag_check(flags, permissioned_dex=True, feature_batch=True):
    """Generic preflight1 flag stage, in source order."""
    if flags & flags_mask(permissioned_dex):
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def generic_preflight(flags=0, domain_present=False, permissioned_dex=True,
                      feature_batch=True):
    """No macro feature gate; extra-features check precedes flag mask."""
    if not extra_features(domain_present, permissioned_dex):
        return "temDISABLED"
    return flag_check(flags, permissioned_dex, feature_batch)


def own_preflight(flags=0, domain_present=False, expiration=None,
                  cancel_sequence=None, pays=None, gets=None):
    """CreateOffer::preflight in source order."""
    pays = USD if pays is None else pays
    gets = XRP if gets is None else gets
    if flags & TF_HYBRID and not domain_present:
        return "temINVALID_FLAG"
    if (flags & TF_IMMEDIATE_OR_CANCEL) and (flags & TF_FILL_OR_KILL):
        return "temINVALID_FLAG"
    if expiration is not None and expiration == 0:
        return "temBAD_EXPIRATION"
    if cancel_sequence is not None and cancel_sequence == 0:
        return "temBAD_SEQUENCE"
    if not pays["legal"] or not gets["legal"]:
        return "temBAD_AMOUNT"
    if pays["native"] and gets["native"]:
        return "temBAD_OFFER"
    if pays["value"] <= 0 or gets["value"] <= 0:
        return "temBAD_OFFER"
    if (pays["currency"] == gets["currency"]
            and pays["issuer"] == gets["issuer"]):
        return "temREDUNDANT"
    if pays["currency"] == "BAD" or gets["currency"] == "BAD":
        return "temBAD_CURRENCY"
    if pays["native"] != (not pays["issuer"]) or \
            gets["native"] != (not gets["issuer"]):
        return "temBAD_ISSUER"
    return "tesSUCCESS"


def check_accept_asset(issuer_exists=True, retry=False,
                       deposit_preauth=True, own_issuance=False,
                       require_auth=False, line_exists=True,
                       authorized=True, deep_frozen=False):
    """CreateOffer::checkAcceptAsset in source order (non-native pays)."""
    if not issuer_exists:
        return "terNO_ACCOUNT" if retry else "tecNO_ISSUER"
    if deposit_preauth and own_issuance:
        return "tesSUCCESS"
    if require_auth:
        if not line_exists:
            return "terNO_LINE" if retry else "tecNO_LINE"
        if not authorized:
            return "terNO_AUTH" if retry else "tecNO_AUTH"
    if own_issuance:
        return "tesSUCCESS"
    if not line_exists:
        return "tesSUCCESS"
    if deep_frozen:
        return "tecFROZEN"
    return "tesSUCCESS"


def preclaim(account_exists=True, frozen_pays=False, frozen_gets=False,
             funds=10, account_sequence=10, cancel_sequence=None,
             expired=False, deposit_preauth=True, pays_native=False,
             accept_result="tesSUCCESS", domain_present=False,
             in_domain=True):
    """CreateOffer::preclaim in source order. funds models accountFunds."""
    if not account_exists:
        return "terNO_ACCOUNT"
    if frozen_pays or frozen_gets:
        return "tecFROZEN"
    if funds <= 0:
        return "tecUNFUNDED_OFFER"
    if cancel_sequence is not None and account_sequence <= cancel_sequence:
        return "temBAD_SEQUENCE"
    if expired:
        return "tecEXPIRED" if deposit_preauth else "tesSUCCESS"
    if not pays_native and accept_result != "tesSUCCESS":
        return accept_result
    if domain_present and not in_domain:
        return "tecNO_PERMISSION"
    return "tesSUCCESS"


def flow_cross(flags=0, in_balance=100, taker_in=100, taker_out=50,
               actual_in=0, actual_out=0, flow_result="tesSUCCESS",
               removable=(), exception=False, balance_after=100,
               in_native=True, out_native=False):
    """Modelled flowCross branch level; returns (result, after, params).

    after is (in, out) remaining offer amounts; params records the modelled
    flow() arguments (threshold bump, partial-payment, deliver cap, paths).
    """
    params = {"threshold_bumped": bool(flags & TF_PASSIVE),
              "partial_payment": not bool(flags & TF_FILL_OR_KILL),
              "offer_crossing": "sell" if flags & TF_SELL else "yes",
              "deliver_capped": bool(flags & TF_SELL),
              "xrp_intermediate_path": (not in_native and not out_native),
              "removed": tuple(removable)}
    if exception:
        return ("tecINTERNAL", (taker_in, taker_out), params)
    if in_balance <= 0:
        return ("tecUNFUNDED_OFFER", (taker_in, taker_out), params)
    after_in, after_out = taker_in, taker_out
    if flow_result == "tesSUCCESS":
        if balance_after <= 0:
            after_in, after_out = 0, 0
        elif flags & TF_SELL:
            after_in = max(0, taker_in - actual_in)
            # Quality preserved: scale out by remaining in (modelled).
            after_out = taker_out * after_in // taker_in if taker_in else 0
        else:
            after_out = max(0, taker_out - actual_out)
            after_in = taker_in * after_out // taker_out if taker_out else 0
    return ("tesSUCCESS", (after_in, after_out), params)


def apply_guts(flags=0, cancel_sequence=None, cancel_exists=False,
               expired=False, deposit_preauth=True, tick_rounds_to_zero=False,
               cross_result="tesSUCCESS", place_in=100, place_out=50,
               crossed=False, open_ledger=False, fix1578=True,
               immediate_killed=True, prior_balance=10**9, reserve=10**7,
               creator_exists=True, owner_dir_full=False,
               book_dir_full=False, hybrid_domain_present=True):
    """Modelled applyGuts; returns (result, apply_main_sandbox, effects)."""
    effects = []
    result = "tesSUCCESS"
    if cancel_sequence is not None and cancel_exists:
        effects.append("cancel_offer_deleted")
    if expired:
        return ("tecEXPIRED" if deposit_preauth else "tesSUCCESS",
                True, tuple(effects))
    if tick_rounds_to_zero:
        return (result, True, tuple(effects))
    if cross_result == "tecFAILED_PROCESSING" and open_ledger:
        cross_result = "telFAILED_PROCESSING"
    if cross_result != "tesSUCCESS":
        return (cross_result, True, tuple(effects))
    if place_in < 0 or place_out < 0:
        return ("tefINTERNAL", True, tuple(effects))
    if place_in == 0 or place_out == 0:
        effects.append("fully_crossed_no_place")
        return (result, True, tuple(effects))
    if flags & TF_FILL_OR_KILL:
        return ("tecKILLED" if fix1578 else "tesSUCCESS", False,
                tuple(effects))
    if flags & TF_IMMEDIATE_OR_CANCEL:
        if not crossed and immediate_killed:
            return ("tecKILLED", False, tuple(effects))
        return ("tesSUCCESS", True, tuple(effects))
    if not creator_exists:
        return ("tefINTERNAL", False, tuple(effects))
    if prior_balance < reserve:
        if not crossed:
            result = "tecINSUF_RESERVE_OFFER"
        return (result, True, tuple(effects))
    if owner_dir_full:
        return ("tecDIR_FULL", True, tuple(effects))
    effects.append("owner_count_plus_1")
    if book_dir_full:
        return ("tecDIR_FULL", True, tuple(effects))
    if flags & TF_HYBRID:
        if not hybrid_domain_present:
            return ("tecINTERNAL", True, tuple(effects))
        effects.append("hybrid_open_book_additional_books")
    effects.append("offer_inserted")
    return ("tesSUCCESS", True, tuple(effects))


def do_apply(apply_main):
    """doApply sandbox selection."""
    return "main_sandbox" if apply_main else "cancel_sandbox"


def check(name, detail, ok):
    return {"case": name, "detail": detail, "pass": bool(ok)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gates, flags.
    add(check("format_required_fields_present",
              "both soeREQUIRED fields present ok; one absent rejected, no TER",
              format_check({"sfTakerPays", "sfTakerGets"}) == "format_ok"
              and format_check({"sfTakerPays"}) == "format_rejected"))
    add(check("no_macro_gate_no_domain_permissioned_off_passes",
              "no sfDomainID and PermissionedDEX off: extra-features pass",
              generic_preflight(permissioned_dex=False) == "tesSUCCESS"))
    add(check("domain_present_permissioned_off_tem_disabled",
              "sfDomainID present, PermissionedDEX off -> temDISABLED",
              generic_preflight(domain_present=True,
                                permissioned_dex=False) == "temDISABLED"
              and generic_preflight(domain_present=True) == "tesSUCCESS"))
    add(check("extra_feature_gate_precedes_invalid_flag",
              "domain gate off plus invalid flag -> temDISABLED first",
              generic_preflight(flags=1, domain_present=True,
                                permissioned_dex=False) == "temDISABLED"))
    add(check("flags_zero_and_offer_bits_pass_mask",
              "flags 0 and passive|sell|hybrid pass mask when DEX on",
              flag_check(0) == "tesSUCCESS"
              and flag_check(TF_PASSIVE | TF_SELL | TF_HYBRID)
              == "tesSUCCESS"))
    add(check("flags_hybrid_permissioned_off_invalid",
              "tfHybrid added to mask when PermissionedDEX off",
              flag_check(TF_HYBRID, permissioned_dex=False)
              == "temINVALID_FLAG"))
    add(check("flags_low_bit_and_canonical",
              "low bit invalid; tfFullyCanonicalSig alone passes",
              flag_check(1) == "temINVALID_FLAG"
              and flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn without featureBatch -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"))

    # Own preflight.
    add(check("preflight_hybrid_without_domain_invalid",
              "tfHybrid without sfDomainID -> temINVALID_FLAG",
              own_preflight(flags=TF_HYBRID) == "temINVALID_FLAG"))
    add(check("preflight_hybrid_with_domain_passes",
              "tfHybrid with sfDomainID passes own preflight",
              own_preflight(flags=TF_HYBRID, domain_present=True)
              == "tesSUCCESS"))
    add(check("preflight_ioc_and_fok_both_invalid",
              "tfImmediateOrCancel and tfFillOrKill -> temINVALID_FLAG",
              own_preflight(flags=TF_IMMEDIATE_OR_CANCEL | TF_FILL_OR_KILL)
              == "temINVALID_FLAG"))
    add(check("preflight_expiration_zero_bad_expiration",
              "sfExpiration present and zero -> temBAD_EXPIRATION",
              own_preflight(expiration=0) == "temBAD_EXPIRATION"))
    add(check("preflight_cancel_sequence_zero_bad_sequence",
              "sfOfferSequence present and zero -> temBAD_SEQUENCE",
              own_preflight(cancel_sequence=0) == "temBAD_SEQUENCE"))
    add(check("preflight_illegal_net_bad_amount",
              "either amount not legal-net -> temBAD_AMOUNT",
              own_preflight(pays=amount(legal=False)) == "temBAD_AMOUNT"
              and own_preflight(gets=amount(native=True, legal=False))
              == "temBAD_AMOUNT"))
    add(check("preflight_xrp_for_xrp_bad_offer",
              "both amounts native -> temBAD_OFFER",
              own_preflight(pays=XRP, gets=XRP) == "temBAD_OFFER"))
    add(check("preflight_zero_or_negative_amount_bad_offer",
              "zero or negative amount on either side -> temBAD_OFFER",
              own_preflight(pays=amount(value=0)) == "temBAD_OFFER"
              and own_preflight(gets=amount(native=True, value=-1))
              == "temBAD_OFFER"))
    add(check("preflight_same_currency_and_issuer_redundant",
              "same currency and issuer both sides -> temREDUNDANT",
              own_preflight(pays=USD, gets=amount(
                  value=1, currency="USD", issuer="issuerA"))
              == "temREDUNDANT"))
    add(check("preflight_bad_currency",
              "badCurrency -> temBAD_CURRENCY; native/issuer mismatch -> temBAD_ISSUER",
              own_preflight(pays=amount(currency="BAD", issuer="issuerA"))
              == "temBAD_CURRENCY"
              and own_preflight(pays=amount(currency="USD", issuer=""))
              == "temBAD_ISSUER"))
    add(check("preflight_valid_and_ordering",
              "valid IOU/XRP passes; hybrid check masks expiration zero",
              own_preflight() == "tesSUCCESS"
              and own_preflight(flags=TF_HYBRID, expiration=0)
              == "temINVALID_FLAG"))

    # Preclaim.
    add(check("preclaim_no_account",
              "creator account absent -> terNO_ACCOUNT, before freeze",
              preclaim(account_exists=False, frozen_pays=True)
              == "terNO_ACCOUNT"))
    add(check("preclaim_global_frozen_either_side",
              "global freeze on pays or gets issuer -> tecFROZEN",
              preclaim(frozen_pays=True) == "tecFROZEN"
              and preclaim(frozen_gets=True) == "tecFROZEN"))
    add(check("preclaim_unfunded_zero_funds",
              "accountFunds of taker-gets asset <= 0 -> tecUNFUNDED_OFFER",
              preclaim(funds=0) == "tecUNFUNDED_OFFER"
              and preclaim(funds=-5) == "tecUNFUNDED_OFFER"))
    add(check("preclaim_partially_funded_passes",
              "any positive funds pass, even below full taker-gets",
              preclaim(funds=1) == "tesSUCCESS"))
    add(check("preclaim_cancel_sequence_not_before_account",
              "account sequence <= cancel sequence -> temBAD_SEQUENCE",
              preclaim(account_sequence=10, cancel_sequence=10)
              == "temBAD_SEQUENCE"
              and preclaim(account_sequence=10, cancel_sequence=9)
              == "tesSUCCESS"))
    add(check("preclaim_expired_deposit_preauth_tec_expired",
              "expired with featureDepositPreauth -> tecEXPIRED",
              preclaim(expired=True) == "tecEXPIRED"))
    add(check("preclaim_expired_without_feature_early_success",
              "expired without feature -> tesSUCCESS, accept/domain skipped",
              preclaim(expired=True, deposit_preauth=False,
                       accept_result="tecNO_LINE", domain_present=True,
                       in_domain=False) == "tesSUCCESS"))
    add(check("preclaim_native_pays_skips_accept_asset",
              "native taker-pays skips checkAcceptAsset entirely",
              preclaim(pays_native=True, accept_result="tecNO_LINE")
              == "tesSUCCESS"))
    add(check("preclaim_accept_failure_propagates",
              "non-native pays accept failure returns that result",
              preclaim(accept_result="tecNO_AUTH") == "tecNO_AUTH"))
    add(check("preclaim_domain_not_member_no_permission",
              "sfDomainID present, account not in domain -> tecNO_PERMISSION",
              preclaim(domain_present=True, in_domain=False)
              == "tecNO_PERMISSION"
              and preclaim(domain_present=True, in_domain=True)
              == "tesSUCCESS"))
    add(check("preclaim_order_frozen_masks_unfunded",
              "freeze precedes funds; funds precede cancel sequence",
              preclaim(frozen_pays=True, funds=0) == "tecFROZEN"
              and preclaim(funds=0, cancel_sequence=99)
              == "tecUNFUNDED_OFFER"))

    # checkAcceptAsset.
    add(check("accept_no_issuer_retry_variants",
              "issuer absent: tecNO_ISSUER, or terNO_ACCOUNT on retry",
              check_accept_asset(issuer_exists=False) == "tecNO_ISSUER"
              and check_accept_asset(issuer_exists=False, retry=True)
              == "terNO_ACCOUNT"))
    add(check("accept_own_issuance_always_passes",
              "own issuance passes with feature on, and later branch off",
              check_accept_asset(own_issuance=True, require_auth=True,
                                 line_exists=False) == "tesSUCCESS"
              and check_accept_asset(own_issuance=True,
                                     deposit_preauth=False,
                                     require_auth=False,
                                     line_exists=False) == "tesSUCCESS"))
    add(check("accept_require_auth_no_line_variants",
              "require-auth, no trust line: tecNO_LINE / terNO_LINE",
              check_accept_asset(require_auth=True, line_exists=False)
              == "tecNO_LINE"
              and check_accept_asset(require_auth=True, line_exists=False,
                                     retry=True) == "terNO_LINE"))
    add(check("accept_require_auth_unauthorized_variants",
              "require-auth, unauthorized line: tecNO_AUTH / terNO_AUTH",
              check_accept_asset(require_auth=True, authorized=False)
              == "tecNO_AUTH"
              and check_accept_asset(require_auth=True, authorized=False,
                                     retry=True) == "terNO_AUTH"))
    add(check("accept_deep_frozen_line",
              "deep-frozen trust line -> tecFROZEN",
              check_accept_asset(deep_frozen=True) == "tecFROZEN"))
    add(check("accept_no_line_without_require_auth_passes",
              "no line and no require-auth: passes, line created later",
              check_accept_asset(line_exists=False) == "tesSUCCESS"))

    # flowCross (modelled branch level).
    add(check("flow_unfunded_taker_tec_unfunded",
              "in-balance <= 0 at crossing -> tecUNFUNDED_OFFER unchanged",
              flow_cross(in_balance=0)[:2]
              == ("tecUNFUNDED_OFFER", (100, 50))))
    add(check("flow_passive_threshold_and_partial_params",
              "passive bumps threshold; partial allowed unless fill-or-kill",
              flow_cross(flags=TF_PASSIVE)[2]["threshold_bumped"]
              and flow_cross()[2]["partial_payment"]
              and not flow_cross(flags=TF_FILL_OR_KILL)[2]
              ["partial_payment"]))
    add(check("flow_sell_deliver_cap_and_scaling",
              "sell caps deliver at max and scales remainder by sold in",
              flow_cross(flags=TF_SELL, actual_in=40)[1] == (60, 30)
              and flow_cross(flags=TF_SELL)[2]["deliver_capped"]
              and flow_cross(flags=TF_SELL)[2]["offer_crossing"] == "sell"))
    add(check("flow_nonsell_scaling_remaining_out",
              "non-sell scales remainder in by remaining out",
              flow_cross(actual_out=20)[1] == (60, 30)))
    add(check("flow_iou_iou_xrp_intermediate_path",
              "both sides non-native adds XRP intermediate path (modelled)",
              flow_cross(in_native=False, out_native=False)[2]
              ["xrp_intermediate_path"]
              and not flow_cross()[2]["xrp_intermediate_path"]))
    add(check("flow_removable_offers_and_exception",
              "stale offers recorded for deletion; exception -> tecINTERNAL",
              flow_cross(removable=("offerA",))[2]["removed"] == ("offerA",)
              and flow_cross(exception=True)[0] == "tecINTERNAL"))
    add(check("flow_funds_exhausted_clears_remainder",
              "post-cross in-balance <= 0 clears both remainder amounts",
              flow_cross(actual_out=10, balance_after=0)[1] == (0, 0)))

    # applyGuts / doApply.
    add(check("apply_cancel_existing_deleted",
              "existing cancel offer deleted; missing one is not an error",
              "cancel_offer_deleted" in apply_guts(
                  cancel_sequence=5, cancel_exists=True)[2]
              and apply_guts(cancel_sequence=5, cancel_exists=False)[0]
              == "tesSUCCESS"))
    add(check("apply_expired_short_circuit_after_cancel",
              "expired in apply returns tecEXPIRED/tesSUCCESS, main sandbox",
              apply_guts(cancel_sequence=5, cancel_exists=True,
                         expired=True)[:2] == ("tecEXPIRED", True)
              and apply_guts(expired=True, deposit_preauth=False)[0]
              == "tesSUCCESS"))
    add(check("apply_tick_round_to_zero_no_place",
              "tick-size rounding to zero returns success, nothing placed",
              apply_guts(tick_rounds_to_zero=True)
              == ("tesSUCCESS", True, ())))
    add(check("apply_cross_result_passthrough_and_tel",
              "cross tec passes through; failed-processing on open ledger "
              "becomes telFAILED_PROCESSING",
              apply_guts(cross_result="tecUNFUNDED_OFFER")[0]
              == "tecUNFUNDED_OFFER"
              and apply_guts(cross_result="tecFAILED_PROCESSING",
                             open_ledger=True)[0] == "telFAILED_PROCESSING"))
    add(check("apply_negative_remainder_tef_internal",
              "negative post-cross remainder -> tefINTERNAL",
              apply_guts(place_in=-1)[0] == "tefINTERNAL"))
    add(check("apply_fully_crossed_no_place",
              "zero remainder either side: fully crossed, nothing placed",
              apply_guts(place_in=0, place_out=0)[2]
              == ("fully_crossed_no_place",)))
    add(check("apply_fill_or_kill_killed_variants",
              "unfilled fill-or-kill: tecKILLED with fix1578 else tesSUCCESS, "
              "cancel sandbox either way",
              apply_guts(flags=TF_FILL_OR_KILL)[:2] == ("tecKILLED", False)
              and apply_guts(flags=TF_FILL_OR_KILL, fix1578=False)[:2]
              == ("tesSUCCESS", False)))
    add(check("apply_immediate_or_cancel_variants",
              "IoC uncrossed killed with feature, crossed succeeds, "
              "remainder never placed",
              apply_guts(flags=TF_IMMEDIATE_OR_CANCEL)[:2]
              == ("tecKILLED", False)
              and apply_guts(flags=TF_IMMEDIATE_OR_CANCEL, crossed=True)[0]
              == "tesSUCCESS"
              and apply_guts(flags=TF_IMMEDIATE_OR_CANCEL,
                             immediate_killed=False)[0] == "tesSUCCESS"))
    add(check("apply_reserve_insufficient_not_crossed",
              "prior balance below reserve, uncrossed -> tecINSUF_RESERVE_OFFER",
              apply_guts(prior_balance=1, reserve=10)[0]
              == "tecINSUF_RESERVE_OFFER"))
    add(check("apply_reserve_insufficient_crossed_no_place",
              "prior balance below reserve but crossed: tesSUCCESS, "
              "remainder not placed",
              apply_guts(prior_balance=1, reserve=10, crossed=True)
              == ("tesSUCCESS", True, ())))
    add(check("apply_creator_missing_tef_internal",
              "creator entry missing at placement -> tefINTERNAL, "
              "cancel sandbox",
              apply_guts(creator_exists=False)[:2] == ("tefINTERNAL", False)))
    add(check("apply_owner_dir_full_before_owner_count",
              "owner directory full -> tecDIR_FULL, owner count untouched",
              apply_guts(owner_dir_full=True)
              == ("tecDIR_FULL", True, ())))
    add(check("apply_book_dir_full_after_owner_count",
              "book directory full -> tecDIR_FULL after owner count +1",
              apply_guts(book_dir_full=True)
              == ("tecDIR_FULL", True, ("owner_count_plus_1",))))
    add(check("apply_place_success_owner_count_and_insert",
              "placement adjusts owner count +1 and inserts offer",
              apply_guts() == ("tesSUCCESS", True,
                               ("owner_count_plus_1", "offer_inserted"))))
    add(check("apply_hybrid_additional_books_and_missing_domain",
              "hybrid adds open-book entry; missing domain -> tecINTERNAL",
              "hybrid_open_book_additional_books" in apply_guts(
                  flags=TF_HYBRID)[2]
              and apply_guts(flags=TF_HYBRID,
                             hybrid_domain_present=False)[0]
              == "tecINTERNAL"))
    add(check("doapply_sandbox_selection",
              "second element selects main vs cancel sandbox in doApply",
              do_apply(True) == "main_sandbox"
              and do_apply(False) == "cancel_sandbox"))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
