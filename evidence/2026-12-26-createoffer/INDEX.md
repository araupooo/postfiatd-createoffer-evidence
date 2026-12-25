# Claim index — CreateOffer

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd; crossing cases are modelled at branch level only.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:152-156; src/libxrpl/protocol/STTx.cpp:90-94`; `format_required_fields_present` | format ok / format_rejected (modelling label, no TER) | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:147-150; src/xrpld/app/tx/detail/CreateOffer.cpp:46-54`; `no_macro_gate_no_domain_permissioned_off_passes` | tesSUCCESS (no macro gate) | verified |
| C3 | `src/xrpld/app/tx/detail/CreateOffer.cpp:46-54; src/xrpld/app/tx/detail/Transactor.h:422-423`; `domain_present_permissioned_off_tem_disabled` | temDISABLED / tesSUCCESS when enabled | verified |
| C4 | `src/xrpld/app/tx/detail/Transactor.h:416-426`; `extra_feature_gate_precedes_invalid_flag` | temDISABLED, flag not reached | verified |
| C5 | `include/xrpl/protocol/TxFlags.h:98-104; src/xrpld/app/tx/detail/CreateOffer.cpp:56-66`; `flags_zero_and_offer_bits_pass_mask` | tesSUCCESS | verified |
| C6 | `src/xrpld/app/tx/detail/CreateOffer.cpp:56-66`; `flags_hybrid_permissioned_off_invalid` | temINVALID_FLAG | verified |
| C7 | `include/xrpl/protocol/TxFlags.h:60-63,98-104; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_and_canonical` | temINVALID_FLAG / tesSUCCESS | verified |
| C8 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C9 | `src/xrpld/app/tx/detail/CreateOffer.cpp:74-77`; `preflight_hybrid_without_domain_invalid` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/CreateOffer.cpp:74-77,145`; `preflight_hybrid_with_domain_passes` | tesSUCCESS | verified |
| C11 | `src/xrpld/app/tx/detail/CreateOffer.cpp:79-86`; `preflight_ioc_and_fok_both_invalid` | temINVALID_FLAG | verified |
| C12 | `src/xrpld/app/tx/detail/CreateOffer.cpp:88-94`; `preflight_expiration_zero_bad_expiration` | temBAD_EXPIRATION | verified |
| C13 | `src/xrpld/app/tx/detail/CreateOffer.cpp:96-101`; `preflight_cancel_sequence_zero_bad_sequence` | temBAD_SEQUENCE | verified |
| C14 | `src/xrpld/app/tx/detail/CreateOffer.cpp:103-107`; `preflight_illegal_net_bad_amount` | temBAD_AMOUNT | verified |
| C15 | `src/xrpld/app/tx/detail/CreateOffer.cpp:109-113`; `preflight_xrp_for_xrp_bad_offer` | temBAD_OFFER | verified |
| C16 | `src/xrpld/app/tx/detail/CreateOffer.cpp:114-118`; `preflight_zero_or_negative_amount_bad_offer` | temBAD_OFFER | verified |
| C17 | `src/xrpld/app/tx/detail/CreateOffer.cpp:120-130`; `preflight_same_currency_and_issuer_redundant` | temREDUNDANT | verified |
| C18 | `src/xrpld/app/tx/detail/CreateOffer.cpp:131-143`; `preflight_bad_currency` | temBAD_CURRENCY / temBAD_ISSUER | verified |
| C19 | `src/xrpld/app/tx/detail/CreateOffer.cpp:74-77,145`; `preflight_valid_and_ordering` | tesSUCCESS; hybrid masks expiration | verified |
| C20 | `src/xrpld/app/tx/detail/CreateOffer.cpp:163-165`; `preclaim_no_account` | terNO_ACCOUNT | verified |
| C21 | `src/xrpld/app/tx/detail/CreateOffer.cpp:171-176`; `preclaim_global_frozen_either_side` | tecFROZEN | verified |
| C22 | `src/xrpld/app/tx/detail/CreateOffer.cpp:178-184`; `preclaim_unfunded_zero_funds` | tecUNFUNDED_OFFER | verified |
| C23 | `src/xrpld/app/tx/detail/CreateOffer.cpp:178-184,230`; `preclaim_partially_funded_passes` | tesSUCCESS | verified |
| C24 | `src/xrpld/app/tx/detail/CreateOffer.cpp:188-193`; `preclaim_cancel_sequence_not_before_account` | temBAD_SEQUENCE / tesSUCCESS | verified |
| C25 | `src/xrpld/app/tx/detail/CreateOffer.cpp:195-206`; `preclaim_expired_deposit_preauth_tec_expired` | tecEXPIRED | verified |
| C26 | `src/xrpld/app/tx/detail/CreateOffer.cpp:195-206`; `preclaim_expired_without_feature_early_success` | tesSUCCESS early, later checks skipped | verified |
| C27 | `src/xrpld/app/tx/detail/CreateOffer.cpp:208-219`; `preclaim_native_pays_skips_accept_asset` | tesSUCCESS | verified |
| C28 | `src/xrpld/app/tx/detail/CreateOffer.cpp:211-219`; `preclaim_accept_failure_propagates` | accept result propagated | verified |
| C29 | `src/xrpld/app/tx/detail/CreateOffer.cpp:221-228`; `preclaim_domain_not_member_no_permission` | tecNO_PERMISSION / tesSUCCESS | verified |
| C30 | `src/xrpld/app/tx/detail/CreateOffer.cpp:163-193`; `preclaim_order_frozen_masks_unfunded` | tecFROZEN, then tecUNFUNDED_OFFER | verified |
| C31 | `src/xrpld/app/tx/detail/CreateOffer.cpp:246-255`; `accept_no_issuer_retry_variants` | tecNO_ISSUER / terNO_ACCOUNT | verified |
| C32 | `src/xrpld/app/tx/detail/CreateOffer.cpp:257-262,291-297`; `accept_own_issuance_always_passes` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/CreateOffer.cpp:264-272`; `accept_require_auth_no_line_variants` | tecNO_LINE / terNO_LINE | verified |
| C34 | `src/xrpld/app/tx/detail/CreateOffer.cpp:277-288`; `accept_require_auth_unauthorized_variants` | tecNO_AUTH / terNO_AUTH | verified |
| C35 | `src/xrpld/app/tx/detail/CreateOffer.cpp:307-315`; `accept_deep_frozen_line` | tecFROZEN | verified |
| C36 | `src/xrpld/app/tx/detail/CreateOffer.cpp:299-305`; `accept_no_line_without_require_auth_passes` | tesSUCCESS | verified |
| C37 | `src/xrpld/app/tx/detail/CreateOffer.cpp:335-342`; `flow_unfunded_taker_tec_unfunded` | tecUNFUNDED_OFFER, unchanged (modelled) | verified |
| C38 | `src/xrpld/app/tx/detail/CreateOffer.cpp:362-370,409-423`; `flow_passive_threshold_and_partial_params` | threshold bumped; partial unless FoK (modelled) | verified |
| C39 | `src/xrpld/app/tx/detail/CreateOffer.cpp:387-407,453-495`; `flow_sell_deliver_cap_and_scaling` | sell cap; remainder scaled (modelled) | verified |
| C40 | `src/xrpld/app/tx/detail/CreateOffer.cpp:497-510`; `flow_nonsell_scaling_remaining_out` | remainder scaled (modelled) | verified |
| C41 | `src/xrpld/app/tx/detail/CreateOffer.cpp:380-386`; `flow_iou_iou_xrp_intermediate_path` | intermediate path added (modelled) | verified |
| C42 | `src/xrpld/app/tx/detail/CreateOffer.cpp:425-432,517-522`; `flow_removable_offers_and_exception` | removable deleted; tecINTERNAL (modelled) | verified |
| C43 | `src/xrpld/app/tx/detail/CreateOffer.cpp:438-447`; `flow_funds_exhausted_clears_remainder` | remainder cleared (modelled) | verified |
| C44 | `src/xrpld/app/tx/detail/CreateOffer.cpp:613-627`; `apply_cancel_existing_deleted` | cancel deleted; missing not error | verified |
| C45 | `src/xrpld/app/tx/detail/CreateOffer.cpp:629-642`; `apply_expired_short_circuit_after_cancel` | tecEXPIRED / tesSUCCESS, main sandbox | verified |
| C46 | `src/xrpld/app/tx/detail/CreateOffer.cpp:649-691`; `apply_tick_round_to_zero_no_place` | tesSUCCESS, nothing placed | verified |
| C47 | `src/xrpld/app/tx/detail/CreateOffer.cpp:734-741`; `apply_cross_result_passthrough_and_tel` | tec passthrough / telFAILED_PROCESSING | verified |
| C48 | `src/xrpld/app/tx/detail/CreateOffer.cpp:753-761`; `apply_negative_remainder_tef_internal` | tefINTERNAL | verified |
| C49 | `src/xrpld/app/tx/detail/CreateOffer.cpp:763-767`; `apply_fully_crossed_no_place` | tesSUCCESS, nothing placed | verified |
| C50 | `src/xrpld/app/tx/detail/CreateOffer.cpp:793-801`; `apply_fill_or_kill_killed_variants` | tecKILLED / tesSUCCESS, cancel sandbox | verified |
| C51 | `src/xrpld/app/tx/detail/CreateOffer.cpp:803-815`; `apply_immediate_or_cancel_variants` | tecKILLED uncrossed / tesSUCCESS | verified |
| C52 | `src/xrpld/app/tx/detail/CreateOffer.cpp:821-840`; `apply_reserve_insufficient_not_crossed` | tecINSUF_RESERVE_OFFER | verified |
| C53 | `src/xrpld/app/tx/detail/CreateOffer.cpp:821-840`; `apply_reserve_insufficient_crossed_no_place` | tesSUCCESS, remainder not placed | verified |
| C54 | `src/xrpld/app/tx/detail/CreateOffer.cpp:817-819`; `apply_creator_missing_tef_internal` | tefINTERNAL, cancel sandbox | verified |
| C55 | `src/xrpld/app/tx/detail/CreateOffer.cpp:842-859`; `apply_owner_dir_full_before_owner_count` | tecDIR_FULL, owner count untouched | verified |
| C56 | `src/xrpld/app/tx/detail/CreateOffer.cpp:858-903`; `apply_book_dir_full_after_owner_count` | tecDIR_FULL after owner count +1 | verified |
| C57 | `src/xrpld/app/tx/detail/CreateOffer.cpp:858-938`; `apply_place_success_owner_count_and_insert` | tesSUCCESS, owner count +1, inserted | verified |
| C58 | `src/xrpld/app/tx/detail/CreateOffer.cpp:533-579,922-929`; `apply_hybrid_additional_books_and_missing_domain` | additional books / tecINTERNAL | verified |
| C59 | `src/xrpld/app/tx/detail/CreateOffer.cpp:941-959`; `doapply_sandbox_selection` | main vs cancel sandbox | verified |
