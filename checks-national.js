// Ukraine (Prozorro), TED eForms (Portugal, Romania, Czechia), Chile and the UK: one check set with
// per-family labels and scope (docs/score-ukraine.md, docs/score-ted.md); South Korea's checks come precomputed.
'use strict';

// South Korea (KONEPS). Each contract's checks are computed when the static files are built
// (tools/korea-site-checks.py) by the calibration's own code (tools/korea-label-checks.py), one letter per check
// in KR_CHECK_ORDER: s signal, c clear, u unknown. The B checks read the tender's bid opening (개찰결과,
// tools/korea-bid-features.py); unknown when it was not found. Checks with no points either way are not shown.
// One index (owner 2026-11-03), measured on three label sets pooled (2026-11-11): tenders the KFTC found rigged,
// contracts tied to court corruption convictions and contracts the Board of Audit and Inspection faulted, against
// the same contracting offices' other contracts.
// Points (2026-11-11, research/calibration/korea-collusion-results.md, "EB on controlled bases"): empirical Bayes,
// 10 x log2 of each check's posterior ratio. Each check's raw controlled ln LR (SE from buyer resampling, floored at
// the counting error) is shrunk toward a normal prior fitted across all of Korea's checks; it replaced the
// shrink-and-25th-percentile rule, which predicted held-out cases worse (tools/korea-eb-rating.py). The ratio quoted
// is 2^(points / 10). Negative points are evidence against: they lower the index.
// Controls: competition and execution at equal contract value, business type and period
// (tools/korea-bid-controls.py); price (B12, B8, K7) also at equal bid-count result (BC2 and B5 signal/clear), so it
// adds only what the competition family does not already say; concentration (G3, G4, N4) at equal contract value,
// rigged prices taken as inflated x1.3, shares recomputed with the deflated amount (tools/korea-buyer-share-size.py).
// Families (owner 2026-10-24, stopgap until a joint model): competition, price, concentration, execution; per family
// only the heaviest positive and the heaviest negative count. Price slot (owner 2026-10-25): where the bid opening
// states a lower award limit, FLOOR-GAP (B12, cut 1.01 points) scores the price and K7 is out of scope; B12 clear
// carries negative points. The index is floored at 0.
const KONEPS_NOT_ASSESSED = 'Korean checks were not computed for this record: it is shown for browsing and is not assessed.';
// Letters by position. The first 25 are in every built file; BC2, BV1, B8 and C11 were appended 2026-11-02 (files built
// before then lack them, so those checks read as unknown).
const KR_CHECK_ORDER = ['G2', 'G3', 'G4', 'G5', 'G6', 'N1', 'N2', 'N4', 'N5', 'U2', 'K1', 'K2', 'K3', 'K4', 'K5', 'K6',
  'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'K7', 'B12', 'BC2', 'BV1', 'B8', 'C11', 'Z1', 'J1', 'Q1', 'D1'];
const KR_BASE_LETTERS = 25;
const KR_NO_OPENING = 'The tender’s bid opening (개찰결과) was not found: not assessable.';
const KR_EVIDENCE = (ratio, how) => `Among tenders the Fair Trade Commission found rigged, contracts tied to corruption convictions and contracts the Board of Audit and Inspection faulted, its rate was ${ratio} times that of the same contracting offices’ other contracts${how ? `, ${how}` : ''}.`;
// points: signal points (negative: evidence against); ratio: [2^(points / 10), how it was controlled]; clearPoints: points when clear.
const KR_CHECKS = [
  { code: 'BC2', family: 'competition', id: 'kr-two-bids', label: 'Exactly two bids',
    points: 9.4, ratio: ['1.9', 'at equal contract value, business type and period'],
    signal: 'Exactly two bids were opened in this tender (개찰결과).', caveat: 'Specialised or small markets often draw few bidders lawfully.',
    clear: 'One bid, or three or more bids, were opened.', unknown: KR_NO_OPENING },
  { code: 'BV1', family: 'competition', id: 'kr-one-valid-bid', label: 'Only one valid bid among several',
    points: 6.7, ratio: ['1.6', 'at equal contract value, business type and period'],
    signal: 'Two or more bids were opened but only one was valid (the others rejected or invalid), as when cover bids are entered to be thrown out.',
    caveat: 'Bids are also rejected for honest mistakes.',
    clear: 'One bid, or more than one valid bid.', unknown: 'The bid opening (개찰결과) was not found or does not say which bids were valid: not assessable.' },
  // Z1 (2026-11-20): own family 'cover', so it adds to the competition family, except where exactly two bids (BC2) or
  // restricted competition (K5) also signal: there the pair test showed no gain over the heavier one, so Z1 joins the
  // competition family (heaviest counts). With BV1, B5 and B4 the pair was worth about the sum
  // (research/calibration/korea-collusion-results.md, Z1 pair test). Points: frozen fold 0 at equal contract value, 1.68.
  { code: 'Z1', family: 'cover', id: 'kr-cover-bid-high', label: 'A losing bid at 92–106 % of the estimated price',
    points: 7.5, ratio: ['1.7', 'at equal contract value, on tenders held out while the range was chosen'],
    signal: 'The highest losing bid was 92–106 % of the estimated price (예정가격): a bid placed where it cannot win, as cover bids are.',
    caveat: 'A bidder may also misjudge the price or bid high on purpose when it does not want the work.',
    clear: 'Every losing bid was below 92 % or at 106 % or more of the estimated price.',
    unknown: 'The bid opening (개찰결과) was not found or has no losing bid with a rate: not assessable.' },
  // J1, Q1, D1 (2026-11-24, Gemini-neon catalogue; research/calibration/korea-collusion-results.md, "Gemini-neon
  // catalogue tests"): ranges chosen leaving one rigging case out, LR at equal contract value, points shrunk toward all
  // Korean checks (empirical Bayes, the 'value x type x period' prior of 2026-11-11). Rated on rigging cases only.
  // J1 shares the cover family with Z1 (both read cover bids above the winner; the family maximum handles the overlap).
  // Q1 and D1 share a timing family (stopgap until a joint model).
  { code: 'J1', family: 'cover', id: 'kr-bid-skew', label: 'Bids bunched high with a lower winner',
    points: 12.2, ratio: ['2.3', 'at equal contract value, rigged tenders only, on 13 cases'],
    signal: 'The bid amounts are skewed to the left (skewness between -1.47 and -0.43, four or more bidders): most bids sit together near the top and the winning bid lies below them, the shape cover bids placed above an agreed winner leave.',
    caveat: 'Rests on few cases; honest bids also take this shape when one bidder prices much more keenly.',
    clear: 'The bid amounts are not skewed this way.', unknown: 'Fewer than four bidders, or the bid opening (개찰결과) was not found: not assessable.' },
  { code: 'Q1', family: 'timing', id: 'kr-long-window', label: 'Bidding period of 25 days or more',
    points: 6.4, ratio: ['1.6', 'at equal contract value, rigged tenders only'],
    signal: 'Twenty-five days or more passed between the notice and the bid deadline.',
    caveat: 'Large works have long statutory bidding periods, so this partly marks complex tenders.',
    clear: 'The bidding period was shorter than 25 days.', unknown: 'The notice or its deadline was not found: not assessable.' },
  { code: 'D1', family: 'timing', id: 'kr-slow-signing', label: 'Signed 29 days or more after the bid opening',
    points: 7.4, ratio: ['1.7', 'at equal contract value, rigged tenders only'],
    signal: 'The first contract from this tender was signed 29 days or more after the bid opening.',
    caveat: 'Signing also waits lawfully for budgets, appeals or document checks.',
    clear: 'Signed within 29 days of the bid opening.', unknown: 'The bid opening or the signing date was not found: not assessable.' },
  { code: 'B12', family: 'price', id: 'kr-floor-gap', label: 'Winning bid well above the lower award limit',
    points: 6.4, ratio: ['1.6', 'at equal contract value, business type, period and bid-count result (exactly two bids, large gap between the two lowest)'], clearPoints: -5.8,
    signal: 'The winning bid is at least 1.01 percentage points (of the reserve price) above the tender’s lower award limit (낙찰하한율), where Korean bids usually cluster.',
    caveat: 'A bidder may also simply price higher.',
    clear: 'The winning bid is within 1.01 percentage points of the tender’s lower award limit (낙찰하한율), where competitive bids cluster. Rigged tenders were rarely this close to the floor, so this lowers the index by 5.8 points.',
    unknown: 'The bid opening (개찰결과) states no lower award limit, or was not found: not assessable.' },
  { code: 'K7', family: 'price', id: 'kr-award-near-reserve', label: 'Award at 92.2 % or more of the reserve price',
    points: 4.1, ratio: ['1.3', 'at equal contract value, business type, period and bid-count result (exactly two bids, large gap between the two lowest)'],
    signal: 'The contract amount is between 92.2 % and 100 % of the reserve price (예정가격).', caveat: 'Lawful awards also come close to the reserve price.',
    clear: 'The contract amount is below 92.2 % of the reserve price, or above it.', unknown: 'No reserve price or amount published, or the tender states a lower award limit (the gap to it then scores the price): not assessable.' },
  { code: 'B8', family: 'price', id: 'kr-exact-floor', label: 'Winning bid exactly at the lower award limit',
    // Dropped 2026-11-17 (owner's open item): a signal worth -1.4 points read as evidence against, and the pooled
    // one-index fit puts B8 at 0 (korea-collusion-results.md). Zero points hide it.
    points: 0, ratio: ['1.0', 'at equal contract value, business type, period and bid-count result (exactly two bids, large gap between the two lowest)'],
    signal: 'The winning bid is within 0.01 percentage points of the tender’s lower award limit (낙찰하한율), as when the winner knows the reserve price in advance.',
    caveat: 'Many bidders aim at the floor, and some land on it by chance.',
    clear: 'The winning bid is not at the lower award limit.', unknown: 'The bid opening (개찰결과) states no lower award limit, or was not found: not assessable.' },
  { code: 'B5', family: 'competition', id: 'kr-bid-gap', label: 'Large gap between the two lowest bids',
    points: 5.2, ratio: ['1.4', 'at equal contract value, business type and period'],
    signal: 'The gap between the two lowest valid bids is large against the spread of the other valid bids (above the 90th percentile for this business type and year), the pattern cover bids placed above an agreed winner leave.',
    caveat: 'It also arises by chance.',
    clear: 'The gap between the two lowest valid bids is within the usual range.', unknown: 'Fewer than three valid bids, or the bid opening (개찰결과) was not found: not assessable.' },
  { code: 'N4', family: 'concentration', id: 'kr-supplier-dependence', label: 'Supplier holds 25 % or more of the buyer’s yearly amount',
    points: 9, ratio: ['1.9', 'at equal contract value'],
    signal: 'This supplier’s contracts make up at least 25 % of the contracting office’s contract amount for the signing year.', caveat: 'A sole specialist supplier is often lawful.',
    clear: 'This supplier holds less than 25 % of the office’s yearly contract amount.', unknown: 'Supplier number or the office’s yearly total unknown: not assessable.' },
  { code: 'G3', family: 'concentration', id: 'kr-buyer-share', label: 'Large share of the buyer’s yearly procurement',
    points: 6.1, ratio: ['1.5', 'at equal contract value'],
    signal: 'This contract alone is at least 5 % of the contracting office’s contract amount for its signing year.', caveat: 'Large purchases are often lawful.',
    clear: 'Below 5 % of the office’s yearly contract amount.', unknown: 'The office’s yearly total is unknown: not assessable.' },
  { code: 'G4', family: 'concentration', id: 'kr-concentration', label: 'Concentrated awards within a business type',
    points: 4.1, ratio: ['1.3', 'at equal contract value'],
    signal: 'This supplier won at least 60 % of the contracting office’s contracts of this business type in the signing year (10 or more contracts).', caveat: '',
    clear: 'The supplier holds less than 60 % of the office’s contracts of this type that year.', unknown: 'Fewer than 10 contracts of this type at the office that year, or no supplier number: not assessable.' },
  { code: 'K5', family: 'competition', id: 'kr-restricted-competition', label: 'Restricted or nominated competition',
    points: -0.8, ratio: ['0.95', 'at equal contract value, business type and period'],
    signal: 'Awarded by restricted (제한경쟁) or nominated (지명경쟁) competition, which limits who may bid.', caveat: 'Restrictions are often lawful (region, licence, performance record).',
    clear: 'Open competition or another method in the original contract (a later version may name another method).', unknown: 'Contract method not published, or the original contract is not in the data: not assessable.' },
  { code: 'C11', family: 'execution', id: 'kr-price-increase', label: 'Contract price increased',
    points: -4.4, ratio: ['0.74', 'at equal contract value, business type and period'],
    signal: 'A later version of the contract raised its amount (within two years of signing).', caveat: 'Prices also rise lawfully with added work or indexation.',
    clear: 'No price increase in the two years after signing.', unknown: 'A long-term contract (장기계속, yearly tranches), or signed less than two years ago with no increase so far: not assessable.' },
  { code: 'G5', family: 'execution', id: 'kr-amendments', label: 'Three or more contract changes',
    points: -4.4, ratio: ['0.74', 'at equal contract value, business type and period'],
    signal: 'The contract was changed three or more times within two years of signing.', caveat: 'Long works are often amended lawfully.',
    clear: 'Fewer than three changes in the two years after signing.', unknown: 'A long-term contract (장기계속, yearly tranches), or signed less than two years ago with fewer than three changes so far: not assessable.' },
  { code: 'B7', family: 'competition', id: 'kr-same-minute', label: 'Bids submitted in the same minute',
    points: -2.4, ratio: ['0.85', 'at equal contract value, business type and period'],
    signal: 'At least two bids in this tender (2 to 20 bids) were submitted in the same minute, as when one party enters several bids.', caveat: 'Bids also bunch lawfully before a deadline.',
    clear: 'No two bids were submitted in the same minute, or the tender drew one bid or more than 20.', unknown: KR_NO_OPENING },
  { code: 'B4', family: 'competition', id: 'kr-bid-dispersion', label: 'Bid amounts unusually close together',
    points: 0.3, ratio: ['1.02', 'at equal contract value, business type and period'],
    signal: 'The valid bids are unusually close to one another (coefficient of variation below the 10th percentile for this business type and year).', caveat: 'Korean bids cluster near the lower award limit by design, so this is a weak signal.',
    clear: 'The valid bids are spread as usual.', unknown: 'Fewer than three valid bids, or the bid opening (개찰결과) was not found: not assessable.' },
  { code: 'B1', family: 'competition', id: 'kr-single-bid', label: 'Single bid',
    points: -5.9, ratio: ['0.66', 'at equal contract value, business type and period'],
    signal: 'Only one bid was opened in this tender (개찰결과).', caveat: 'Rigging needs cover bids, so lone bids were rarely rigged; a lone bid can still mean competitors were kept out.',
    clear: 'Two or more bids were opened.', unknown: KR_NO_OPENING },
];
function krSignalReason(k) {
  return [k.signal, k.ratio && KR_EVIDENCE(...k.ratio), k.caveat].filter(Boolean).join(' ');
}
function getAssessmentKoneps(c) {
  const letters = typeof c.koreaChecks === 'string' && c.koreaChecks.length >= KR_BASE_LETTERS ? c.koreaChecks : null;
  if (!letters) return { checks: [], applicable: 0, evaluated: 0, unknown: 0, unknownApplicability: 0, notApplicable: 0, signals: 0, excludedReason: KONEPS_NOT_ASSESSED };
  const letter = code => letters[KR_CHECK_ORDER.indexOf(code)] || 'u';
  const floorStated = letter('B12') === 's' || letter('B12') === 'c';
  // Only checks with points (for or against) are shown.
  const shown = KR_CHECKS.filter(k => k.points !== 0 || k.clearPoints < 0);
  const checks = shown.map(k => {
    const { code, id, label } = k;
    if (code === 'K7' && floorStated) {
      const reason = 'This tender states a lower award limit, so the gap to it scores the price instead (one price check per tender).';
      return { id, label, family: k.family, applicability: 'no', status: 'not-applicable', weight: null, reason, explanation: reason, severity: indicatorSeverity(0).id, severityLabel: indicatorSeverity(0).label };
    }
    const l = letter(code);
    const status = l === 's' ? 'signal' : l === 'c' ? 'clear' : 'unknown';
    const family = code === 'Z1' && (letter('BC2') === 's' || letter('K5') === 's') ? 'competition' : k.family;
    const points = status === 'signal' ? k.points : status === 'clear' && k.clearPoints < 0 ? k.clearPoints : null;
    const reason = status === 'signal' ? krSignalReason(k) : status === 'clear' ? k.clear : k.unknown;
    const severity = indicatorSeverity(status === 'signal' ? k.points : 0);
    return { id, label, family, applicability: 'yes', status, weight: points,
      reason, explanation: reason, severity: severity.id, severityLabel: severity.label };
  });
  return { checks, excludedReason: null };
}

// Ukraine (Prozorro) and Portugal/Romania (TED eForms): one engine, per-family
// labels and scope. Methods: docs/score-ukraine.md, docs/score-ted.md. Checks were
// fixed before these cohorts were downloaded; French thresholds are not applied.
// Ukrainian points from labelled cases (docs/score-ukraine.md, research/calibration/ukraine-results-2026-10-14.md).
const UA_POINTS = { amendments3: 6, amendments5: 10, termExtension: 4, termExtensionBonus: 6, betterBidDisqualified: 4, buyerShare: 2.2, directContract: 11 };
// D2 (v3.7): a direct-contract report of at least UAH 200,000, the open-tender threshold for goods and services
// (research/calibration/ukraine-candidate-indicators.md, census on the linked conviction cohort: LR 2.18).
const UA_DIRECT_CONTRACT_MIN = 200000;
// R1 (v3.6): a contract of at least 5 % of the buyer's UAH contract total for the tender's creation year
// (research/calibration/ukraine-candidate-indicators.md, part 4). v3.8: 2.2 points (30 in v3.6-3.7): at the same
// contract value, allowing convicted prices 30 % overpricing, the LR is 1.21 (25th percentile 1.16), so the
// unadjusted LR 6.5 measured size, which prosecutions favour (research/calibration/ukraine-buyer-share-size-results.json). Assessed only for buyer-years the cohort
// covers completely; the bundled cohort runs 2024-09-01 → 2026-09-01, so only 2025 is complete.
const UA_BUYER_SHARE = 0.05;
const UA_COMPLETE_YEARS = { 'prozorro-3buyers-2024-2026': new Set(['2025']) };
// Random samples of tenders, not every tender of a buyer: repetition, concentration and buyer share are not assessable.
const UA_SAMPLE_COHORTS = new Set(['prozorro-abovethreshold-2026-06-08']);
const UA_SAMPLE_REASON = 'Random sample of tenders, not every tender of this buyer: not assessable.';
// Romania (v3.9): buyer share (RO2) and supplier dependence (N4) from the Competition Council bid-rigging decisions,
// at equal contract value with rigged prices taken as inflated x1.3 (LR at the 25th percentile 1.15 and 1.27;
// unadjusted 1.73 and 1.83, mostly size): research/calibration/romania-bid-rigging-results.md, tools/romania-buyer-share-size.py.
// TED lists above-threshold awards only, so the denominators are the buyer's SEAP contract totals (seapYear, from
// data/romania-seap-totals.json via tools/import-ted-cohorts.py); years without four quarterly SEAP exports are unknown.
const RO_POINTS = { buyerShare: 2, supplierDependence: 3.4 };
const RO_BUYER_SHARE = 0.05, RO_SUPPLIER_DEPENDENCE = 0.25;
const RO_NO_SEAP = 'No complete SEAP contract export for this buyer and year (2024 and 2025 are loaded): not assessable.';
const UA_TERM_EXTENSION_TYPES = ['durationExtension', 'fiscalYearExtension'];
const NATIONAL_FAMILIES = {
  // Ukraine v3.5: points from court verdicts and bid-rigging decisions (docs/score-ukraine.md). Other
  // countries keep their own points: a check's weight is set per jurisdiction, never shared by default.
  prozorro: { prefix: 'ua', doc: 'docs/score-ukraine.md', category: c => c.category, notScored: new Set(['reporting']), singleOfferPoints: 1, directAwardPoints: 10,
    directLabel: 'Negotiated procedure without competition', directReason: 'negotiation or negotiation.quick',
    outOfScope: { directKind: 'Offer and direct-award checks are excluded for direct-contract reports (reporting), which are recorded without a procedure. Concentration remains assessable where cohort data permits.',
      increase: 'Linked contract samples expose change metadata, not comparable dated amounts: increase out of scope.' } },
  // Romania v3.7: Competition Council bid-rigging decisions measured repeated awards without competition
  // (LR 0.38) and concentration (LR 1.09, fails the holdout); a token point each. Czechia and Portugal unchanged.
  ted: { prefix: 'ted', doc: 'docs/score-ted.md', notScored: new Set(), category: c => /^\d{8}/.test(c.cpv || '') ? c.cpv.slice(0, 2) : null,
    countryPoints: { ROU: { repeatedDirect: 1, concentration: 1, source: 'Romanian Competition Council bid-rigging decisions' } },
    directLabel: 'Negotiated without prior publication', directReason: 'eForms procedure code neg-wo-call',
    outOfScope: { directKind: 'Procedure code outside the known competitive/direct list: not assessed.',
      increase: 'Contract modification notices are separate TED notices, not imported: increase out of scope.' } },
  fts: { prefix: 'uk', doc: 'docs/score-uk.md', notScored: new Set(), category: c => /^\d{8}/.test(c.cpv || '') ? c.cpv.slice(0, 2) : null,
    directLabel: 'Award without prior publication', directReason: 'OCDS procurementMethod limited',
    outOfScope: { directKind: 'Procurement method not published in this notice: not assessed.',
      increase: 'Contract change notices are separate Find a Tender notices, not imported: increase out of scope.' } },
  chile: { prefix: 'cl', doc: 'docs/score-chile.md', notScored: new Set(), category: c => c.category || null,
    directLabel: 'Direct deal (trato directo)', directReason: 'trato directo',
    directOutOfScope: 'This source lists licitaciones only: direct deals (trato directo) are published as purchase orders, not imported. Out of scope, not clear.',
    outOfScope: { directKind: 'Procedure name not published: not assessed.',
      increase: 'Contract modifications are not in this OCDS source: increase out of scope.' } },
};
function nationalSupplierIdentity(c) {
  // Find a Tender rows carry the platform party id, plus a Companies House number when published.
  const ids = c.dataFamily === 'fts' ? (c.supplierIds || []).filter(x => x.identifierType === 'GB-FTS') : c.supplierIds || [];
  if (ids.length !== 1) return null;
  const { id, identifierType } = ids[0];
  return ['EDRPOU', 'RNOKPP', 'NIF', 'CUI', 'ICO', 'GB-FTS', 'CL-RUT', 'pseudonym'].includes(identifierType) && typeof id === 'string' && id.trim() ? `${identifierType}:${id.trim()}` : null;
}
function nationalOffersKnown(c) { return Number.isInteger(c.offers) && c.offers > 0; }
function nationalSingle(c) { return c.procedureDirect === false && c.offers === 1; }
function getAssessmentNational(c) {
  const spec = NATIONAL_FAMILIES[c.dataFamily];
  const excludedReason = c.dataStatus === 'unverified' ? 'Unverified record: calculations excluded.' : null;
  const checks = [];
  function add(id, label, family, applicability, evaluable, triggered, weight, reason) {
    if (excludedReason) { applicability = 'unknown'; evaluable = false; reason = excludedReason; }
    const status = applicability === 'no' ? 'not-applicable' : applicability !== 'yes' || !evaluable ? 'unknown' : triggered ? 'signal' : 'clear';
    const severity = indicatorSeverity(weight || 0);
    checks.push({ id, label, family, applicability, status, weight: status === 'signal' ? weight : null, reason, explanation: reason, severity: severity.id, severityLabel: severity.label });
  }
  const p = spec.prefix, competitive = c.procedureDirect === false, direct = c.procedureDirect === true, supplier = nationalSupplierIdentity(c);
  // A known type the method deliberately does not score is out of scope, not unknown.
  const unknownKind = spec.notScored.has(c.procedure) ? 'no' : 'unknown';
  const singlePoints = spec.singleOfferPoints ?? 12;
  add(`${p}-single-offer`, 'Single offer in a competitive procedure', 'competition', competitive ? 'yes' : direct ? 'no' : unknownKind, nationalOffersKnown(c), c.offers === 1, singlePoints,
    direct ? 'Procedure without competition: one offer is expected, not a signal.' : !competitive ? spec.outOfScope.directKind :
    !nationalOffersKnown(c) ? (c.offersNote || 'Number of offers for this lot not published.') :
    singlePoints === 12 ? `${c.offers} offer(s) published for this lot (${c.procedure}). One offer: 12 points, all amounts. Admissibility is not assessed.` :
    `${c.offers} offer(s) published for this lot (${c.procedure}). One offer: ${singlePoints} point(s), all amounts, lowered from 12 because among Ukrainian tenders in criminal verdicts it was less frequent than among the same buyers' other tenders. Admissibility is not assessed.`);
  const directPoints = spec.directAwardPoints ?? 18, countryPoints = spec.countryPoints?.[c.country];
  add(`${p}-direct-award`, `Award without competition (${spec.directLabel})`, 'competition', spec.directOutOfScope ? 'no' : c.procedureDirect == null ? unknownKind : 'yes', c.procedureDirect != null, direct, directPoints,
    spec.directOutOfScope ? spec.directOutOfScope : c.procedureDirect == null ? spec.outOfScope.directKind : direct ? `${c.procedure} (${spec.directReason}): award without a competitive call. ${directPoints === 18 ? '18 points, all amounts.' : `${directPoints} points, all amounts, lowered from 18: among Ukrainian tenders in criminal verdicts negotiated procedures were about twice as frequent as among the same buyers' other tenders.`} A lawful ground may apply (urgency, exclusivity, failed call); not assessed here.` : `Competitive procedure (${c.procedure}): no direct-award signal.`);
  if (c.dataFamily === 'prozorro') {
    const reporting = c.procedure === 'reporting', uah = c.currency === 'UAH' && Number.isFinite(c.amount);
    add('ua-direct-contract', 'Direct contract of UAH 200,000 or more', 'competition', reporting ? 'yes' : 'no', uah, uah && c.amount >= UA_DIRECT_CONTRACT_MIN, UA_POINTS.directContract,
      !reporting ? 'Not a direct-contract report (reporting): outside this check’s scope.' :
      !uah ? 'Amount not in UAH: not compared with the UAH threshold (no currency conversion).' :
      c.amount >= UA_DIRECT_CONTRACT_MIN ? `Direct contract of ${Math.round(c.amount).toLocaleString('en')} UAH, at or above UAH 200,000, the open-tender threshold for goods and services. ${UA_POINTS.directContract} points: among Ukrainian tenders in criminal verdicts direct contracts this large were about twice as frequent as among the same buyers' other completed purchases. Thresholds differ for works (UAH 1.5 million) and some exemptions apply; neither is assessed here.` :
      'Direct contract below UAH 200,000.');
  }
  const rs = c.nationalRepeatedSingle;
  add(`${p}-repeated-single-offer`, 'Repeated single-offer awards to the same supplier', 'competition', nationalSingle(c) ? 'yes' : competitive && nationalOffersKnown(c) || direct ? 'no' : unknownKind, Boolean(rs), rs?.count >= 3,
    graduated(rs?.count || 0, 3, 10, 12, EDITORIAL_MAX), !nationalSingle(c) ? 'Not a single-offer competitive award: outside the repetition scope.' : UA_SAMPLE_COHORTS.has(c.cohortId) ? UA_SAMPLE_REASON : rs ? `Same buyer and supplier ${supplier}: ${rs.count} distinct procedure(s) in this cohort won with a single offer. From 12 points at 3, linear to 30 at 10.` : 'Supplier identifier not usable (not a national registration number): repetition not assessable.');
  const rd = c.nationalRepeatedDirect;
  add(`${p}-repeated-direct`, 'Repeated awards without competition to the same supplier', 'competition', spec.directOutOfScope ? 'no' : direct ? 'yes' : c.procedureDirect == null ? unknownKind : 'no', Boolean(rd), rd?.count >= 3,
    countryPoints ? countryPoints.repeatedDirect : graduated(rd?.count || 0, 3, 10, 18, EDITORIAL_MAX), spec.directOutOfScope ? spec.directOutOfScope : !direct ? 'Not an award without competition: outside the repetition scope.' : UA_SAMPLE_COHORTS.has(c.cohortId) ? UA_SAMPLE_REASON : rd ? `Same buyer and supplier ${supplier}: ${rd.count} distinct procedure(s) without competition in this cohort. ${countryPoints ? `${countryPoints.repeatedDirect} point from 3, lowered from 18–60: in ${countryPoints.source} repeated awards without competition were rarer than among the same buyers' other contracts.` : 'From 18 points at 3, linear to 30 at 10.'} Lawful grounds may apply to each.` : 'Supplier identifier not usable: repetition not assessable.');
  const k = c.nationalConcentration;
  add(`${p}-concentration`, 'Concentrated awards within a category', 'competition', supplier ? 'yes' : 'unknown', Boolean(k?.sufficient), k?.share >= 0.6,
    countryPoints ? countryPoints.concentration : graduated(k?.share || 0, 0.6, 1, 12, EDITORIAL_MAX), supplier && UA_SAMPLE_COHORTS.has(c.cohortId) ? UA_SAMPLE_REASON : k ? `Same buyer and category ${k.category}: ${k.wins}/${k.known} procedures won by this supplier, out of ${k.total} (${Math.round(k.coverage * 100)} % with an identified winner; lots of one procedure count once). Minimum 10 and 80 %; ${countryPoints ? `${countryPoints.concentration} point from 60 %, lowered from 12–40: in ${countryPoints.source} concentration was barely more frequent than among the same buyers' other contracts.` : 'from 12 points at 60 % to 30 at 100 %.'} ${k.sufficient ? '' : 'Insufficient sample or coverage: not assessed.'}` : 'Supplier identity or category unknown: applicability not established.');
  if (c.dataFamily === 'ted' && c.country === 'ROU') {
    const sy = c.seapYear, ron = c.currency === 'RON' && Number.isFinite(c.amount), share = sy && ron ? c.amount / sy.totalRon : null;
    add('ro-buyer-share', 'Large share of the buyer’s yearly procurement', 'competition', 'yes', share != null, share >= RO_BUYER_SHARE, RO_POINTS.buyerShare,
      !sy ? RO_NO_SEAP : !ron ? 'Amount not in RON: not compared with the buyer’s RON total (no currency conversion).' :
      `${(share * 100).toFixed(1)} % of this buyer’s SEAP contract total for ${sy.year} (${Math.round(sy.totalRon).toLocaleString('en')} RON, framework ceilings counted once). ` +
      (share >= RO_BUYER_SHARE ? `${RO_POINTS.buyerShare} points at 5 % or more: in procedures the Romanian Competition Council found rigged a contract this large relative to its buyer was about 1.9 times as frequent as in the same buyers’ other contracts, but at the same contract value only about 1.2 times: most of the difference is size. Large purchases are often lawful.` : 'Below the 5 % threshold.'));
    const dep = sy && sy.supplierRon != null && sy.totalRon > 0 ? sy.supplierRon / sy.totalRon : null;
    add('ro-supplier-dependence', 'Supplier holds 25 % or more of the buyer’s yearly amount', 'competition', supplier ? 'yes' : 'unknown', dep != null, dep >= RO_SUPPLIER_DEPENDENCE, RO_POINTS.supplierDependence,
      !sy ? RO_NO_SEAP : sy.supplierRon == null ? 'Not exactly one supplier CUI published for this lot: not assessable.' :
      `This supplier’s SEAP contracts with the buyer make up ${(dep * 100).toFixed(1)} % of the buyer’s ${sy.year} total (a contract with several winners split equally). ` +
      (dep >= RO_SUPPLIER_DEPENDENCE ? `${RO_POINTS.supplierDependence} points at 25 % or more: in procedures the Romanian Competition Council found rigged it was about 2.2 times as frequent as in the same buyers’ other contracts, about 1.4 times at the same contract value. A sole specialist supplier is often lawful.` : 'Below the 25 % threshold.'));
  }
  add('amount-increase', 'Relative increase in declared amount', 'execution', 'no', false, false, null, spec.outOfScope.increase);
  if (c.dataFamily === 'prozorro') {
    // Prozorro creates awards in ranking order: an unsuccessful award before the
    // winning one means a better-ranked bid was set aside (docs/score-ukraine.md).
    const amendments = c.contractChanges, types = c.contractChangeTypes || [];
    const extended = Number.isInteger(amendments) && types.some(t => UA_TERM_EXTENSION_TYPES.includes(t));
    const amendmentPoints = (amendments >= 5 ? UA_POINTS.amendments5 : UA_POINTS.amendments3) + (extended ? UA_POINTS.termExtensionBonus : 0);
    add('ua-contract-amendments', 'Three or more contract amendments', 'execution', 'yes', Number.isInteger(amendments), amendments >= 3, amendmentPoints,
      !Number.isInteger(amendments) ? 'Contract record not retrieved: amendments not assessable.' :
      `${amendments} active contract amendment(s). Rationale types: ${types.join(', ') || 'none published'}. Amendments are often lawful (Law on Public Procurement art. 41 permits listed changes). The threshold of three follows StateWatch/Prozorro risk indicator ARI 1-1. ${UA_POINTS.amendments3} points at 3–4 amendments, ${UA_POINTS.amendments5} at 5 or more, plus ${UA_POINTS.termExtensionBonus} when an amendment extends the contract term.`);
    // A separate check so it can be filtered; with three or more amendments it counts through the bonus above (family maximum).
    add('ua-term-extension', 'Contract term extended by amendment', 'execution', 'yes', Number.isInteger(amendments), extended, UA_POINTS.termExtension,
      !Number.isInteger(amendments) ? 'Contract record not retrieved: term extension not assessable.' :
      extended ? `An active amendment extends the contract term (rationale types: ${types.filter(t => UA_TERM_EXTENSION_TYPES.includes(t)).join(', ')}). ${UA_POINTS.termExtension} points with fewer than three amendments; with three or more it adds ${UA_POINTS.termExtensionBonus} points to the amendments check instead. Extensions are often lawful (Law on Public Procurement art. 41 permits some); this check does not assess their grounds.` :
      'No active amendment extends the contract term.');
    const bs = c.uaBuyerShare;
    add('ua-buyer-share', 'Large share of the buyer’s yearly procurement', 'competition', 'yes', Boolean(bs?.complete && bs.share != null), bs?.share >= UA_BUYER_SHARE, UA_POINTS.buyerShare,
      !bs ? 'Buyer share not computed.' : UA_SAMPLE_COHORTS.has(c.cohortId) ? UA_SAMPLE_REASON :
      !bs.complete ? `This cohort does not cover the buyer’s whole year ${bs.year || '(unknown)'}: share not assessable.` :
      bs.share == null ? 'Amount not in UAH: not compared with the buyer’s UAH total (no currency conversion).' :
      `${(bs.share * 100).toFixed(1)} % of this buyer’s UAH contract total for ${bs.year} (${Math.round(bs.total).toLocaleString('en')} UAH, contracts of tenders created that year). ` +
      (bs.share >= UA_BUYER_SHARE ? `${UA_POINTS.buyerShare} points at 5 % or more, all procedures: among Ukrainian tenders in criminal verdicts a contract this large relative to its buyer was about 6.5 times as frequent as among the same buyers’ other tenders, but at the same contract value only about 1.2 times: most of the difference is size, which prosecutions favour. Large purchases are often lawful; this check does not assess need or price.` : 'Below the 5 % threshold.'));
    const dq = c.disqualifiedBefore;
    add('ua-better-bid-disqualified', 'Better-ranked bidder disqualified before the award', 'competition', competitive ? 'yes' : direct ? 'no' : unknownKind, Number.isInteger(dq), dq > 0, UA_POINTS.betterBidDisqualified,
      !competitive ? (direct ? 'Procedure without competition: no ranking of bids.' : spec.outOfScope.directKind) :
      !Number.isInteger(dq) ? 'Award history without dates: disqualifications not assessable.' :
      dq > 0 ? `${dq} better-ranked bidder(s) on this lot had their award declared unsuccessful before this award. ${UA_POINTS.betterBidDisqualified} points, all amounts. Disqualification is often lawful (missing documents, non-compliant offer); read the award decisions linked on the Prozorro page.` :
      'No better-ranked bid set aside before this award on this lot.');
  } else add('short-bidding-period', 'Short bidding period', 'competition', 'no', false, false, null, 'No validated minimum period for this jurisdiction in this method: out of scope.');
  add('long-contract', 'Long declared duration', 'execution', 'no', false, false, null, 'No duration threshold validated for this jurisdiction: out of scope.');
  const applicable = checks.filter(r => r.applicability === 'yes').length;
  const evaluated = checks.filter(r => r.status === 'signal' || r.status === 'clear').length;
  return { checks, applicable, evaluated, unknown: checks.filter(r => r.applicability === 'yes' && r.status === 'unknown').length,
    unknownApplicability: checks.filter(r => r.applicability === 'unknown').length, notApplicable: checks.filter(r => r.status === 'not-applicable').length,
    signals: checks.filter(r => r.status === 'signal').length, excludedReason };
}
