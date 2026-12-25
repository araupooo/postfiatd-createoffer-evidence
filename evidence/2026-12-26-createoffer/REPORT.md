# CreateOffer — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is
modelled inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a
measured value. The accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and
links no upstream code, and observes no ledger. It mirrors branch order only, and models crossing outcomes at branch
level only. Scope is the transactor's preflight, preclaim, and apply paths plus the crossing entry points it calls;
deeper order-book and payment-flow internals are stated as unproven / out of scope in A8 rather than described.
Section A8 separates what is source-proven, what is only modelled, and what is unproven / not executed.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttOFFER_CREATE`, numeric type 7, handled by class `OfferCreate`
  (`include/xrpl/protocol/detail/transactions.macro:147`), which is an alias for `CreateOffer`
  (`src/xrpld/app/tx/detail/CreateOffer.h:98`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:148`), assigns an empty `uint256{}` where a feature gate would sit
  (`include/xrpl/protocol/detail/transactions.macro:149`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:150`). There is therefore NO macro feature gate for this type:
  unlike a gated type, it is not disabled as a whole when any single amendment is off.
- [FAKTA] The format lists two required fields, `sfTakerPays` and `sfTakerGets`, and three optional fields,
  `sfExpiration`, `sfOfferSequence`, and `sfDomainID` (`include/xrpl/protocol/detail/transactions.macro:152-156`).
- [FAKTA] Field types: `sfTakerPays` AMOUNT code 4 and `sfTakerGets` AMOUNT code 5
  (`include/xrpl/protocol/detail/sfields.macro:255-256`), `sfExpiration` UINT32 code 10
  (`include/xrpl/protocol/detail/sfields.macro:76`), `sfOfferSequence` UINT32 code 25
  (`include/xrpl/protocol/detail/sfields.macro:93`), and `sfDomainID` UINT256 code 34
  (`include/xrpl/protocol/detail/sfields.macro:220`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a
  missing required field is therefore rejected before any result code exists. The harness labels that outcome
  `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] The class uses the `Custom` consequences factory (`src/xrpld/app/tx/detail/CreateOffer.h:36`):
  `makeTxConsequences` caps the native spend at the `sfTakerGets` amount when that amount is native, and at zero
  otherwise (`src/xrpld/app/tx/detail/CreateOffer.cpp:35-44`).
- [FAKTA] Although there is no macro gate, the transactor overrides `checkExtraFeatures`: if `sfDomainID` is present
  and `featurePermissionedDEX` is not enabled it returns false, otherwise true
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:46-54`). `featurePermissionedDEX` is declared `Supported::yes` with
  `VoteBehavior::DefaultNo` (`include/xrpl/protocol/detail/features.macro:50`).
- [FAKTA] Generic preflight first looks up the transaction's macro feature and returns `temDISABLED` when that feature
  exists and is not enabled, then returns `temDISABLED` when `checkExtraFeatures` fails, then runs `preflight1` with
  the transactor's flag mask, then the transactor's own `preflight`, then `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:416-434`). For this type the first step finds no feature, so the
  domain/PermissionedDEX check is the only `temDISABLED` source, and it masks any invalid flag.
- [FAKTA] The transactor overrides `getFlagsMask`: with `featurePermissionedDEX` enabled it returns
  `tfOfferCreateMask`; without it, it returns `tfOfferCreateMask | tfHybrid`, so `tfHybrid` is not allowed
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:56-66`).
- [FAKTA] Offer flags are `tfPassive` `0x00010000`, `tfImmediateOrCancel` `0x00020000`, `tfFillOrKill` `0x00040000`,
  `tfSell` `0x00080000`, and `tfHybrid` `0x00100000`, and `tfOfferCreateMask` is the complement of those bits plus the
  universal bits (`include/xrpl/protocol/TxFlags.h:98-104`), where `tfUniversal` is `tfFullyCanonicalSig |
  tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ESTIMASI] The permitted flag bits with PermissionedDEX on evaluate to `0xC01F0000`, so the mask evaluates to
  `0x3FE0FFFF`; with PermissionedDEX off the mask additionally includes `0x00100000`. Flags `0x00000001` intersect
  either mask, while `0x00010000` (passive) intersects neither.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately, `preflight1` returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] Amendments read later in the transactor, each `Supported::yes`: `featureDepositPreauth`
  (`VoteBehavior::DefaultYes`, `include/xrpl/protocol/detail/features.macro:119`), `featureImmediateOfferKilled`
  (`VoteBehavior::DefaultYes`, `include/xrpl/protocol/detail/features.macro:93`), `fix1578`
  (`VoteBehavior::DefaultYes`, `include/xrpl/protocol/detail/features.macro:116`), and `fixReducedOffersV1`
  (`VoteBehavior::DefaultYes`, `include/xrpl/protocol/detail/features.macro:87`).
- [FAKTA] The ledger entry a placed offer creates is `ltOFFER`, code `0x006f`
  (`include/xrpl/protocol/detail/ledger_entries.macro:245`), with required `sfAccount`, `sfSequence`, `sfTakerPays`,
  `sfTakerGets`, `sfBookDirectory`, `sfBookNode`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and
  optional `sfExpiration`, `sfDomainID`, and `sfAdditionalBooks`
  (`include/xrpl/protocol/detail/ledger_entries.macro:246-257`). Placed-offer flag bits are `lsfPassive` `0x00010000`,
  `lsfSell` `0x00020000`, and `lsfHybrid` `0x00040000` (`include/xrpl/protocol/LedgerFormats.h:154-156`).

## A2. Preflight (own)

- [FAKTA] `CreateOffer::preflight` first rejects `tfHybrid` without `sfDomainID` with `temINVALID_FLAG`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:74-77`), then rejects `tfImmediateOrCancel` and `tfFillOrKill` together
  with the same code (`src/xrpld/app/tx/detail/CreateOffer.cpp:79-86`). Passive, sell, and hybrid combine freely at
  this stage; only the immediate-or-cancel / fill-or-kill pair and the hybrid-without-domain case are flag conflicts
  in own preflight.
- [FAKTA] A present `sfExpiration` equal to zero returns `temBAD_EXPIRATION`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:88-94`), and a present `sfOfferSequence` equal to zero returns
  `temBAD_SEQUENCE` (`src/xrpld/app/tx/detail/CreateOffer.cpp:96-101`). Absent optional fields pass both checks, and
  no comparison against ledger time or account sequence happens here.
- [FAKTA] If either amount fails `isLegalNet`, the result is `temBAD_AMOUNT`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:103-107`); `isLegalNet` is declared for `STAmount`
  (`include/xrpl/protocol/STAmount.h:633`).
- [FAKTA] Both amounts native (native for native) returns `temBAD_OFFER`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:109-113`), and either amount less than or equal to zero also returns
  `temBAD_OFFER` (`src/xrpld/app/tx/detail/CreateOffer.cpp:114-118`).
- [FAKTA] Equal currency and equal issuer on both sides returns `temREDUNDANT`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:120-130`). Same currency with different issuers, or same issuer with
  different currencies, passes this check.
- [FAKTA] A `badCurrency()` code on either side returns `temBAD_CURRENCY`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:131-136`); `badCurrency` is declared in
  `include/xrpl/protocol/UintTypes.h:80`.
- [FAKTA] A native/issuer mismatch on either side — native with an issuer, or non-native without one — returns
  `temBAD_ISSUER` (`src/xrpld/app/tx/detail/CreateOffer.cpp:138-143`). Otherwise own preflight returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:145`). It reads no ledger state.
- [ANALISIS] Ordering inside own preflight is observable only between distinct codes: the hybrid check masks a bad
  expiration, expiration masks a bad cancel sequence, and the amount-legality check masks the redundant/bad-currency/
  bad-issuer checks. The two flag conflicts share one code, as do the two `temBAD_OFFER` conditions.

## A3. Preclaim: account, freeze, funds, cancel sequence, expiry, domain

- [FAKTA] Step 1: the creator account entry is read; if absent, the result is `terNO_ACCOUNT`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:163-165`). This precedes every other preclaim check. The account sequence
  is read from that entry (`src/xrpld/app/tx/detail/CreateOffer.cpp:167`).
- [FAKTA] Step 2: if either issuer is globally frozen, the result is `tecFROZEN`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:171-176`). `isGlobalFrozen` returns false for the native issuer and
  otherwise reads the issuer account's global-freeze flag (`src/libxrpl/ledger/View.cpp:183-191`), so a missing issuer
  account is not frozen at this step.
- [FAKTA] Step 3: if `accountFunds` for the `sfTakerGets` asset, with frozen balances counted as zero, is less than or
  equal to zero, the result is `tecUNFUNDED_OFFER` (`src/xrpld/app/tx/detail/CreateOffer.cpp:178-184`). Partial
  funding is enough: any positive available balance passes preclaim even when it is far below the full `sfTakerGets`
  amount. There is no reserve check in preclaim; reserve is an apply-time placement matter (A6).
- [FAKTA] Step 4: if `sfOfferSequence` is present and the account sequence is less than or equal to it, the result is
  `temBAD_SEQUENCE` (`src/xrpld/app/tx/detail/CreateOffer.cpp:188-193`). The cancel sequence must therefore be
  strictly below the current account sequence; equality fails.
- [FAKTA] Step 5: if the offer has expired, preclaim returns `tecEXPIRED` when `featureDepositPreauth` is enabled and
  `tesSUCCESS` when it is not (`src/xrpld/app/tx/detail/CreateOffer.cpp:195-206`). The source comment states the code
  change rides on that amendment as a convenience (`src/xrpld/app/tx/detail/CreateOffer.cpp:197-202`), and that expiry
  is checked again in apply.
- [FAKTA] `hasExpired` is true only when an expiration is present and the parent close time is greater than or equal
  to it (`src/libxrpl/ledger/View.cpp:174-181`); an absent expiration never expires, and expiry exactly at the parent
  close time counts as expired. The expired-without-amendment `tesSUCCESS` is an early success: it skips the
  accept-asset and domain checks below, so an expired offer naming an unauthorized asset or a foreign domain still
  passes preclaim in that configuration. Apply re-checks expiry before crossing (A6).
- [FAKTA] Step 6: when `sfTakerPays` is non-native, `checkAcceptAsset` is called for its issue and any non-success
  result is returned (`src/xrpld/app/tx/detail/CreateOffer.cpp:208-219`). A native `sfTakerPays` skips the check
  entirely.
- [FAKTA] Step 7: when `sfDomainID` is present, the account must be in that domain or the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:221-228`), via `permissioned_dex::accountInDomain`
  (`src/xrpld/app/misc/PermissionedDEXHelpers.cpp:28`). Otherwise preclaim returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:230`). A domain offer therefore faces three distinct domain gates in
  order: the extra-features `temDISABLED` when PermissionedDEX is off (A1), the hybrid-requires-domain
  `temINVALID_FLAG` (A2), and this membership `tecNO_PERMISSION`. Domain existence itself is not separately checked in
  the transactor; membership failure covers it at this layer, and the helper's internals are out of scope (A8).

## A4. checkAcceptAsset

- [FAKTA] `checkAcceptAsset` is only called for a non-native issue and asserts the currency is not native
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:233-244`).
- [FAKTA] If the issuer account does not exist, the result is `terNO_ACCOUNT` when the retry flag is set and
  `tecNO_ISSUER` otherwise (`src/xrpld/app/tx/detail/CreateOffer.cpp:246-255`).
- [FAKTA] With `featureDepositPreauth` enabled, an account accepting its own issuance returns `tesSUCCESS`
  immediately, before any authorization check (`src/xrpld/app/tx/detail/CreateOffer.cpp:257-262`).
- [FAKTA] If the issuer requires authorization, a missing trust line returns `terNO_LINE` on retry or `tecNO_LINE`
  otherwise (`src/xrpld/app/tx/detail/CreateOffer.cpp:264-272`), and a line without the correct-side authorization
  flag returns `terNO_AUTH` on retry or `tecNO_AUTH` otherwise (`src/xrpld/app/tx/detail/CreateOffer.cpp:277-288`).
  The side is chosen by the canonical account ordering (`src/xrpld/app/tx/detail/CreateOffer.cpp:274-280`).
- [FAKTA] Own issuance also returns `tesSUCCESS` later in the function, after the require-auth block, when the
  amendment shortcut did not fire (`src/xrpld/app/tx/detail/CreateOffer.cpp:291-297`). The two own-issuance returns
  differ in reach: with the amendment on, own issuance bypasses even a require-auth issuer with no line; with it off,
  own issuance still passes, but only after the require-auth block has had its chance to fail on a missing or
  unauthorized line.
- [FAKTA] If no trust line exists at this point the result is `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:299-305`); an existing line with either deep-freeze flag returns
  `tecFROZEN` (`src/xrpld/app/tx/detail/CreateOffer.cpp:307-315`); otherwise `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:317`). Absence of a line is therefore not an error outside require-auth:
  the offer may be placed and a line created by later crossing. The retry variants (`ter*`) versus claim variants
  (`tec*`) are selected solely by the apply flags passed in, not by anything in the transaction.

## A5. Crossing entry point: flowCross

- [FAKTA] `applyGuts` reverses pays/gets into taker amounts — during crossing the creator is the taker — and calls
  `flowCross` with two payment sandboxes, the taker amounts, and the optional domain ID, then applies both sandboxes
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:693-694`, `src/xrpld/app/tx/detail/CreateOffer.cpp:711-718`).
- [FAKTA] `flowCross` first re-checks funding: if the in-asset balance is less than or equal to zero it returns
  `tecUNFUNDED_OFFER` with the offer unchanged (`src/xrpld/app/tx/detail/CreateOffer.cpp:335-342`). The comment notes
  fees can push a native-selling account to zero after preclaim (`src/xrpld/app/tx/detail/CreateOffer.cpp:329-334`).
- [FAKTA] For a non-native in-asset issued by another account, a gateway transfer rate above one scales the send
  maximum up by that rate (`src/xrpld/app/tx/detail/CreateOffer.cpp:347-360`); the send maximum is then capped at the
  starting balance (`src/xrpld/app/tx/detail/CreateOffer.cpp:372-374`).
- [FAKTA] The crossing quality threshold is built from the out amount and send maximum, and `tfPassive` increments the
  threshold so only strictly better-quality offers cross (`src/xrpld/app/tx/detail/CreateOffer.cpp:362-370`).
- [FAKTA] When neither side is native, an additional path with the native asset as intermediate between two books is
  built (`src/xrpld/app/tx/detail/CreateOffer.cpp:380-386`); otherwise only the default path is used.
- [FAKTA] `tfSell` switches the crossing mode to sell and raises the deliver amount to the maximum native amount, or
  half the maximum currency value for a non-native out-asset (`src/xrpld/app/tx/detail/CreateOffer.cpp:387-407`).
- [FAKTA] The actual crossing is delegated to the payment engine's `flow()` with the default path, partial payment
  allowed unless `tfFillOrKill`, owner-pays-transfer-fee, the crossing mode, threshold, send maximum, and domain ID
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:409-423`); `flow` is declared in `src/xrpld/app/paths/Flow.h:57`. Book
  traversal, quality-queue order, and per-offer consumption inside `flow()` are out of scope for this pack (A8).
- [FAKTA] Stale offers reported removable by `flow()` are deleted from both sandboxes via `offerDelete`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:425-432`); `offerDelete` is declared at `include/xrpl/ledger/View.h:883`.
- [FAKTA] On crossing success, if the remaining in-asset balance is less than or equal to zero, both remainder amounts
  are cleared so no offer is placed (`src/xrpld/app/tx/detail/CreateOffer.cpp:438-447`).
- [FAKTA] Otherwise the remainder preserves the original quality: a sell offer reduces the in amount by the crossed in
  amount (gateway-rate adjusted, floored at zero) and recomputes the out amount, rounding down under
  `fixReducedOffersV1` and up without it (`src/xrpld/app/tx/detail/CreateOffer.cpp:453-495`); a non-sell offer reduces
  the out amount by the crossed out amount and recomputes the in amount rounding up
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:497-510`).
- [FAKTA] `flowCross` returns `tesSUCCESS` with the remainder even when `flow()` itself did not succeed, leaving the
  offer unchanged in that case (`src/xrpld/app/tx/detail/CreateOffer.cpp:434-436`,
  `src/xrpld/app/tx/detail/CreateOffer.cpp:514-515`). An exception during crossing is caught and returns `tecINTERNAL`
  with the offer unchanged (`src/xrpld/app/tx/detail/CreateOffer.cpp:517-522`). Crossing outcomes are therefore
  modelled in the harness only at this branch level — funded/unfunded, passive threshold, sell deliver cap,
  partial-payment permission, removable-offer deletion, remainder scaling, exhausted-funds clearing, exception — with
  synthetic crossed amounts. No claim is made about which resting offers a real book would consume.

## A6. Apply: cancel, expiry, tick size, placement, hybrid, doApply

- [FAKTA] `applyGuts` reads the five offer flags, both amounts, the domain ID, the cancel sequence, and the offer
  sequence from the transaction sequence/ticket value (`src/xrpld/app/tx/detail/CreateOffer.cpp:586-603`), and records
  the original rate for later placement (`src/xrpld/app/tx/detail/CreateOffer.cpp:604-607`).
- [FAKTA] Cancel first: if `sfOfferSequence` names an existing offer of the same account, it is deleted with
  `offerDelete` and that result is kept; a missing offer is explicitly not an error
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:613-627`). Cancellation happens before the expiry check, so an expired
  offer-creating transaction can still cancel the named offer.
- [FAKTA] Expiry second: if expired, apply returns `tecEXPIRED` with `featureDepositPreauth` enabled or `tesSUCCESS`
  without it, applying the main sandbox either way so the cancellation persists
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:629-642`).
- [FAKTA] Tick size: the minimum tick size of the two issuers, when present, rounds the offer rate; a sell rounds the
  pays side and a buy rounds the gets side, and rounding either side to zero returns success with nothing placed
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:649-691`).
- [FAKTA] After crossing, a `tecFAILED_PROCESSING` result on an open ledger is converted to `telFAILED_PROCESSING`,
  and any non-success crossing result is returned immediately (`src/xrpld/app/tx/detail/CreateOffer.cpp:734-741`).
- [FAKTA] A negative remainder returns `tefINTERNAL` (`src/xrpld/app/tx/detail/CreateOffer.cpp:753-761`); a zero
  remainder on either side means fully crossed and returns success with nothing placed
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:763-767`). The remainder is then reversed back into pays/gets
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:769-773`), and `crossed` records whether crossing changed the amounts
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:750-751`).
- [FAKTA] Fill-or-kill: an unfilled remainder aborts placement, returning `tecKILLED` when `fix1578` is enabled or
  `tesSUCCESS` when it is not, in both cases applying the cancel sandbox so only fees and stale-offer removals persist
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:793-801`).
- [FAKTA] Immediate-or-cancel: the remainder is never placed; an offer that crossed nothing returns `tecKILLED` when
  `featureImmediateOfferKilled` is enabled (cancel sandbox), otherwise `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:803-815`). Fill-or-kill and immediate-or-cancel differ in sandbox choice
  on the killed path only through the amendment switches: fill-or-kill always uses the cancel sandbox here, while
  immediate-or-cancel uses it only for the killed uncrossed case and the main sandbox otherwise.
- [FAKTA] Placement first peeks the creator account; absence returns `tefINTERNAL` with the cancel sandbox
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:817-819`).
- [FAKTA] Reserve: the reserve for owner count plus one is compared against the prior balance (balance before fees,
  `src/xrpld/app/tx/detail/Transactor.h:148`); `accountReserve(n)` is `reserve + n * increment`
  (`include/xrpl/protocol/Fees.h:48-52`). If the prior balance is below that reserve, an uncrossed offer returns
  `tecINSUF_RESERVE_OFFER` and a crossed offer returns `tesSUCCESS`, but in both cases the remainder is not placed
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:821-840`).
- [ESTIMASI] With reserve base 10000000, increment 2000000, and owner count 3, placement requires a prior balance of
  at least 10000000 + 4 * 2000000 = 18000000; exactly that balance passes the strict less-than comparison.
- [FAKTA] The offer is inserted into the owner directory under `keylet::offer(account, offerSequence)`; failure
  returns `tecDIR_FULL` before any owner-count change (`src/xrpld/app/tx/detail/CreateOffer.cpp:842-856`). The owner
  count is then adjusted by plus one (`src/xrpld/app/tx/detail/CreateOffer.cpp:858-859`).
- [FAKTA] The book directory is the quality directory of the book (pays issue, gets issue, domain ID) at the original
  pre-crossing rate, and its directory entry records both currencies, both issuers, the exchange rate, and the domain
  ID when present (`src/xrpld/app/tx/detail/CreateOffer.cpp:865-895`). Failure to append to the book directory returns
  `tecDIR_FULL` after the owner-count adjustment (`src/xrpld/app/tx/detail/CreateOffer.cpp:897-903`). The two
  `tecDIR_FULL` paths therefore differ in partial effects already recorded in the sandbox: owner-directory failure
  precedes the owner-count change, book-directory failure follows it. Whether partial sandbox effects persist is a
  property of the surrounding apply machinery, not modelled here (A8).
- [FAKTA] The placed entry sets account, sequence, book directory, both amounts, owner node, and book node, plus
  expiration, `lsfPassive`, `lsfSell`, and domain ID when applicable, and is inserted; a newly created book is
  registered with the order-book database (`src/xrpld/app/tx/detail/CreateOffer.cpp:905-938`).
- [FAKTA] Hybrid: `applyHybrid` requires the domain ID on the entry or returns `tecINTERNAL`, sets `lsfHybrid`, also
  places the offer into the open (domainless) book directory, records that directory in `sfAdditionalBooks`, and
  returns `tecDIR_FULL` if the open-book append fails (`src/xrpld/app/tx/detail/CreateOffer.cpp:533-579`). A hybrid
  failure result is returned before the entry insert (`src/xrpld/app/tx/detail/CreateOffer.cpp:922-929`).
- [FAKTA] `doApply` runs `applyGuts` against a main sandbox and a cancel sandbox (fees plus unfunded/expired removals)
  and applies exactly one of them according to the returned boolean
  (`src/xrpld/app/tx/detail/CreateOffer.cpp:941-959`).

## A7. Result codes and negative cases

- [FAKTA] Tem codes used: `temBAD_AMOUNT`, `temBAD_CURRENCY`, and `temBAD_EXPIRATION` are adjacent early tem codes
  (`include/xrpl/protocol/TER.h:89-91`), with `temBAD_ISSUER` (`include/xrpl/protocol/TER.h:93`), `temBAD_OFFER`
  (`include/xrpl/protocol/TER.h:95`), `temBAD_SEQUENCE` (`include/xrpl/protocol/TER.h:104`), `temINVALID_FLAG` and
  `temREDUNDANT` (`include/xrpl/protocol/TER.h:111-112`), and `temDISABLED` (`include/xrpl/protocol/TER.h:114`).
- [FAKTA] Tec codes used: `tecUNFUNDED_OFFER` 103 (`include/xrpl/protocol/TER.h:284`), `tecFAILED_PROCESSING` 105
  (`include/xrpl/protocol/TER.h:286`), `tecDIR_FULL` 121 (`include/xrpl/protocol/TER.h:287`), `tecINSUF_RESERVE_OFFER`
  123 (`include/xrpl/protocol/TER.h:289`), `tecNO_ISSUER` 133, `tecNO_AUTH` 134, and `tecNO_LINE` 135
  (`include/xrpl/protocol/TER.h:299-301`), `tecFROZEN` 137 (`include/xrpl/protocol/TER.h:303`), `tecNO_PERMISSION` 139
  (`include/xrpl/protocol/TER.h:305`), `tecINTERNAL` 144 (`include/xrpl/protocol/TER.h:310`), `tecEXPIRED` 148
  (`include/xrpl/protocol/TER.h:314`), and `tecKILLED` 150 (`include/xrpl/protocol/TER.h:316`). `tefINTERNAL` sits in
  the tef range (`include/xrpl/protocol/TER.h:173`), `terNO_ACCOUNT`, `terNO_AUTH`, and `terNO_LINE` in the ter range
  (`include/xrpl/protocol/TER.h:217-219`), and `telFAILED_PROCESSING` in the tel range
  (`include/xrpl/protocol/TER.h:56`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction
  rejection, no TER); domain present with PermissionedDEX off (`temDISABLED`); any flag bit outside the mask —
  including `tfHybrid` with PermissionedDEX off — or inner-batch bit without `featureBatch` (`temINVALID_FLAG`);
  hybrid without domain, or immediate-or-cancel with fill-or-kill (`temINVALID_FLAG`); zero expiration
  (`temBAD_EXPIRATION`); zero cancel sequence (`temBAD_SEQUENCE`); illegal-net amount (`temBAD_AMOUNT`);
  native-for-native or non-positive amount (`temBAD_OFFER`); identical issue both sides (`temREDUNDANT`); bad currency
  (`temBAD_CURRENCY`); native/issuer mismatch (`temBAD_ISSUER`); missing creator (`terNO_ACCOUNT`); globally frozen
  issuer (`tecFROZEN`); zero available funds (`tecUNFUNDED_OFFER`); cancel sequence not below account sequence
  (`temBAD_SEQUENCE`); expired (`tecEXPIRED` or early `tesSUCCESS` by amendment); accept-asset failures
  (`tecNO_ISSUER`/`terNO_ACCOUNT`, `tecNO_LINE`/`terNO_LINE`, `tecNO_AUTH`/`terNO_AUTH`, deep-frozen `tecFROZEN`);
  domain non-membership (`tecNO_PERMISSION`); crossing unfunded (`tecUNFUNDED_OFFER`), crossing exception
  (`tecINTERNAL`), failed processing (`tecFAILED_PROCESSING` or `telFAILED_PROCESSING` on an open ledger); negative
  remainder (`tefINTERNAL`); unfilled fill-or-kill or uncrossed immediate-or-cancel (`tecKILLED` by amendment, else
  `tesSUCCESS`); missing creator at placement (`tefINTERNAL`); insufficient prior reserve uncrossed
  (`tecINSUF_RESERVE_OFFER`); directory full at owner, book, or hybrid open book (`tecDIR_FULL`); hybrid entry without
  domain (`tecINTERNAL`).
- [ANALISIS] Several outcomes share codes across stages — `temINVALID_FLAG` covers mask, batch, hybrid-domain, and
  IoC/FoK conflicts; `tecFROZEN` covers global freeze and deep freeze; `tecUNFUNDED_OFFER` fires in both preclaim and
  crossing — so a caller seeing only the code cannot tell which condition fired. Two expired paths and two killed
  paths change code purely by amendment state, with identical transaction bytes. Negative space: this transactor never
  places an immediate-or-cancel or fill-or-kill remainder, never places a remainder when the prior balance is below
  the placement reserve, never writes `sfPreviousTxnID` / `sfPreviousTxnLgrSeq` itself, and never deletes any offer
  other than the named cancel-sequence offer and stale offers reported removable by crossing.

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format and absence of a macro feature gate, extra-feature and flag-mask rules, own preflight
  checks, ordered preclaim, accept-asset branches, crossing entry-point parameters and remainder arithmetic,
  cancel/expiry/tick-size handling, fill-or-kill and immediate-or-cancel disposal, reserve comparison, placement and
  hybrid directory writes, sandbox selection, and result codes, as cited above at the single pinned commit named at
  the top. Behaviour at any other commit is out of scope.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs and
  synthetic crossed amounts. It does not execute postfiatd, does not serialize transactions, and observes no ledger,
  so it cannot evidence consensus, fee, signature, sequence, delegation, or reserve behaviour beyond the arithmetic
  stated in the source. Crossing is modelled at branch level only: threshold bump, deliver cap, partial-payment
  permission, removable-offer recording, and remainder scaling are modelled parameters and outcomes, not a simulated
  order book. All numeric examples are modelled interpretations, checked for internal consistency by the harness
  cases, not measured on a ledger.
- Unproven / out of scope: deeper book internals inside `flow()` (quality-queue traversal, per-offer consumption,
  transfer-rate application per hop, trust-line creation during crossing), `accountFunds` and `offerDelete` internals,
  domain-membership helper internals, directory-page behaviour, partial-effect persistence after a failing apply step,
  and invariant enforcement are not analysed. Paths the source marks `LCOV_EXCL_LINE` / `LCOV_EXCL_START`
  (directory-full returns, hybrid internal returns) are modelled from the code text; no claim is made that upstream
  tests reach them. The missing-required-field path produces no TER in the source; its harness label is a modelling
  label, flagged wherever it appears.
