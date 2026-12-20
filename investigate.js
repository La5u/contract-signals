// Korean investigation tools. Comparisons are descriptive and never feed the index.
'use strict';

function koreaPeers(c, rows) {
  if (!c.buyerId || !c.businessType || !c.procedureMethod || !validIsoDate(c.date) || c.firstChangeOnly || !(c.amount > 0)) return [];
  return rows.filter(r => r.id !== c.id && r.buyerId === c.buyerId && !r.firstChangeOnly &&
    validIsoDate(r.date)?.slice(0, 4) === c.date.slice(0, 4) && r.businessType === c.businessType &&
    r.procedureMethod === c.procedureMethod && r.amount >= c.amount / 2 && r.amount <= c.amount * 2);
}

function koreaMedian(values) {
  const known = values.filter(Number.isFinite).sort((a,b) => a-b);
  const mid = Math.floor(known.length / 2);
  return { n: known.length, value: known.length < 10 ? null : (known[mid] + known[(known.length - 1) >> 1]) / 2 };
}

// Compare published IDs only. A shared customer is not evidence of competing bids.
function koreaSharedBuyers(rows, buyers, focus) {
  const firms = new Map();
  for (const r of rows) {
    if (!r.buyerId || !buyers.has(r.buyerId)) continue;
    const id = koreaFirm(r);
    if (!id || id === focus) continue;
    if (!firms.has(id)) firms.set(id, {id, name:r.supplier, buyers:new Map(), count:0});
    const firm = firms.get(id);
    if (!firm.buyers.has(r.buyerId)) firm.buyers.set(r.buyerId, []);
    firm.buyers.get(r.buyerId).push(r);
    firm.count++;
  }
  return [...firms.values()].sort((a,b) => b.buyers.size - a.buyers.size || b.count - a.count || a.id.localeCompare(b.id));
}

// Focus on one bidder at a time. Never join separate lots or re-bids just because they share a notice.
function koreaNeighbours(openings, focus) {
  const links = new Map();
  for (const opening of openings) {
    const ids = new Set(opening.bids.map(b => b.bidder).filter(Boolean));
    if (!ids.delete(focus)) continue;
    for (const id of ids) {
      if (!links.has(id)) links.set(id, new Set());
      links.get(id).add(opening.notice);
    }
  }
  return [...links].sort((a,b) => b[1].size - a[1].size || a[0].localeCompare(b[0]));
}

function koreaOpenings(file) {
  return file.opening.map(o => {
    if (!o.columns.includes('bidder')) throw Error('Missing bidder column');
    const bids = o.bids.map(row => {
      const bid = Object.fromEntries(o.columns.map((key,i) => [key, row[i]]));
      const id = bid.bidder;
      // Preserve keyed pseudonyms and keep unidentified bids visible without linking them.
      bid.bidder = typeof id === 'string' && /^individual #[0-9a-f]{12}$/.test(id) ? id : koreaBrn(id);
      return bid;
    });
    return { notice: file.notice, lot: o.bidClsfcNo, round: o.rbidNo, order: o.ord, opened: o.opened, bids };
  });
}

// Portable authenticated file. The passphrase and working copy stay in tab memory.
async function caseFile(password, value, reading = false) {
  const codec = new TextEncoder();
  const bytes = reading ? new Uint8Array(value) : crypto.getRandomValues(new Uint8Array(28));
  const salt = bytes.slice(0, 16), iv = bytes.slice(16, 28);
  const base = await crypto.subtle.importKey('raw', codec.encode(password), 'PBKDF2', false, ['deriveKey']);
  const mode = reading ? 'decrypt' : 'encrypt';
  const key = await crypto.subtle.deriveKey({ name:'PBKDF2', hash:'SHA-256', iterations:600000, salt },
    base, { name:'AES-GCM', length:256 }, false, [mode]);
  const result = await crypto.subtle[mode]({name:'AES-GCM', iv}, key,
    reading ? bytes.slice(28) : codec.encode(JSON.stringify(value)));
  if (!reading) return new Blob([bytes, result]);
  const data = JSON.parse(new TextDecoder().decode(result));
  if (data.version !== 1 || typeof data.name !== 'string' || !Array.isArray(data.records) ||
      !data.records.every(r => typeof r.id === 'string' && Array.isArray(r.sources) && r.sources.every(s=>typeof s==='string') &&
        Array.isArray(r.events) && r.events.every(Array.isArray) && Array.isArray(r.offsets) && Array.isArray(r.unchecked) &&
        Array.isArray(r.signals) && (!r.notice || /^[A-Z0-9]{8,20}$/.test(r.notice)))) throw Error('Invalid case');
  return data;
}

function createInvestigations({pilot = false, download, text: t, openDetail, rows, fetchTender}) {
  const dialog = document.querySelector('#case-dialog');
  const menu = document.querySelector('#cases');
  const cases = [];
  let active;
  const warn = event => { event.preventDefault(); event.returnValue = true; };
  function changed() {
    active.saved = false;
    window.addEventListener('beforeunload', warn);
  }
  const button = (label, action, cls = 'link-button') => {
    const b = element('button', label, cls);
    b.type = 'button';
    b.onclick = action;
    return b;
  };
  const fold = (label, render) => {
    const d = element('details', null, 'kr-fold');
    d.append(element('summary', label));
    d.ontoggle = () => {
      if (d.open && render) { render(d); render = null; }
    };
    return d;
  };
  const note = msg => element('p', msg, 'muted');
  const amount = v => Number.isFinite(v) ? '₩' + v.toLocaleString('en') : '—';
  const scope = full => full ? t('Loaded institution records, before table filters.', '표 필터 적용 전 불러온 기관 자료입니다.')
    : t('Ranked subset only. Counts cannot describe the market.', '순위 표본만 포함합니다. 전체 시장을 대표하지 않습니다.');
  function more(parent, items, render, size = 10) {
    let count = 0;
    const next = button(t('Show more', '더 보기'), page);
    function page() {
      next.remove();
      for (const item of items.slice(count, count + size)) parent.append(render(item));
      count += size;
      if (count < items.length) parent.append(next);
    }
    page();
  }
  const historyRow = r => button([r.date, r.contractId, r.description, amount(r.amount)].join(' · '), () => openDetail(r.id), 'link-button kr-row');
  function profile(panel, p) {
    const selected = rows().filter(r => p.ids.has(r.id)).sort((a,b) => String(b.date).localeCompare(String(a.date)));
    const partners = new Map(), years = new Map();
    for (const r of selected) {
      const year = r.date?.slice(0,4) || '—';
      years.set(year, (years.get(year) || 0) + 1);
      const id = p.role === 'buyer' ? koreaFirm(r) : r.buyerId;
      if (!id) continue;
      if (!partners.has(id)) partners.set(id, []);
      partners.get(id).push(r);
    }
    const box = element('section', null, 'kr-tools');
    box.dataset.noI18n = '';
    box.append(element('strong', t('Award history', '계약 이력') + ' · ' + p.name));
    const bars = element('div', null, 'kr-years');
    for (const [year,n] of years) {
      const bar = element('meter');
      bar.max = selected.length;
      bar.value = n;
      bars.append(element('span', year), bar, element('span', n));
    }
    box.append(bars, note(t('Record year may reflect the first observed change. Only identified counterparties are grouped. Joint suppliers are excluded.',
      '표시 연도는 최초 관측 변경 연도일 수 있습니다. 식별 가능한 상대방만 묶고 공동계약 공급업체는 제외합니다.')));
    const links = [...partners].sort((a,b) => b[1].length - a[1].length);
    more(box, links, ([id, group]) => {
      const name = p.role === 'buyer' ? group[0].supplier : group[0].buyer;
      return fold([name, id, group.length + ' / ' + selected.length, group.at(-1).date, group[0].date].join(' · '),
        d => more(d, group, historyRow));
    }, 5);
    if (p.role === 'supplier' && selected.length) {
      const focus = koreaFirm(selected[0]);
      const notices = [...new Set(selected.map(r => r.noticeId).filter(id => /^[A-Z0-9]{8,20}$/.test(id)))];
      box.append(fold(t('Other suppliers with the same buyers', '같은 발주기관의 다른 공급업체'), d => {
        const firms = koreaSharedBuyers(rows(), partners, focus);
        d.append(note(t('Loaded awards only, before filters. A shared buyer does not establish competition or affiliation.',
          '필터 적용 전 불러온 계약만 집계합니다. 발주기관이 같아도 입찰 경쟁이나 업체 간 관계를 의미하지 않습니다.')));
        if (!firms.length) d.append(note(t('No other identified suppliers in these records.', '이 자료에서 식별된 다른 공급업체가 없습니다.')));
        more(d, firms, firm => fold([firm.name, firm.id,
          t('Shared buyers', '공통 발주기관') + ' ' + firm.buyers.size + ' / ' + partners.size,
          t('Contracts', '계약') + ' ' + firm.count].join(' · '), detail => {
          more(detail, [...firm.buyers], ([id, group]) => {
            const own = partners.get(id);
            return fold([own[0].buyer, id, p.name + ' × ' + own.length, firm.name + ' × ' + group.length].join(' · '), list => {
              for (const [name, records] of [[p.name, own], [firm.name, group]]) {
                list.append(element('h4', name));
                more(list, [...records].sort((a,b) => String(b.date).localeCompare(String(a.date))), historyRow, 5);
              }
            });
          }, 5);
        }), 5);
      }));
      box.append(fold(t('Bidders in this supplier’s openings', '이 업체와 함께 입찰한 업체'), d => {
        const recent = notices.slice(0, 20);
        if (recent.length) d.append(note(t('Distinct notices by latest record date', '최근 계약 기록일 순 공고') + ' · ' + recent.length + ' / ' + notices.length));
        tenderView(d, recent, focus, true);
      }));
    }
    panel.append(box);
  }

  function benchmark(d, c, full) {
    if (!full) {
      d.append(note(t('Choose an institution to compare contracts. The ranked subset is biased.', '순위 표본은 편향되어 있습니다. 비교하려면 기관을 선택하세요.')));
      return;
    }
    const peers = koreaPeers(c, rows());
    d.append(note(t('Other loaded contracts from this buyer, same signing year, business type and method, ½–2× latest amount. Scope and quality can differ. At least 10 known observations per median.',
      '불러온 동일 기관의 같은 체결 연도·업무 구분·계약 방법 중 최종 금액이 0.5~2배인 다른 계약입니다. 범위와 품질은 다를 수 있으며 중앙값은 유효 관측치 10건 이상일 때 표시합니다.')));
    const table = element('table', null, 'kr-grid');
    const line = (tag, cells) => {
      const tr = element('tr');
      for (const cell of cells) tr.append(element(tag, cell));
      table.append(tr);
    };
    line('th', ['', t('Here','해당 계약'), t('Median','중앙값'), t('Known','유효 건수')]);
    for (const [name, read, format] of [
      [t('Offers','입찰 수'), r => r.offers > 0 ? r.offers : null, String],
      [t('Opening to signing (days)','개찰~체결(일)'), r => {
        const days = (Date.parse(r.date) - Date.parse(r.openingDate)) / 86400000;
        return !r.firstChangeOnly && days >= 0 ? days : null;
      }, String],
      [t('Latest amount','최종 금액'), r => r.amount, amount]
    ]) {
      const {n, value} = koreaMedian(peers.map(read));
      line('td', [name, Number.isFinite(read(c)) ? format(read(c)) : '—', value == null ? '—' : format(value), n + ' / ' + peers.length]);
    }
    d.append(table);
    const signals = getIndicators(c);
    if (signals.length && peers.length) {
      const counts = new Map(signals.map(s => [s.id,{n:0,hits:0}]));
      for (const peer of peers) for (const check of getAssessment(peer).checks) {
        const count = counts.get(check.id);
        if (!count || !['clear','signal'].includes(check.status)) continue;
        count.n++;
        if (check.status === 'signal') count.hits++;
      }
      d.append(element('h4', t('How often did the same checks trigger?', '같은 지표가 나타난 빈도')),
        note(t('Evaluated comparisons only. Fewer than 10 suppresses the rate. No effect on ranking.', '평가된 비교 대상만 집계합니다. 10건 미만은 비율을 표시하지 않으며 순위에 영향을 주지 않습니다.')));
      for (const s of signals) {
        const {n,hits} = counts.get(s.id);
        const label = typeof i18nTranslate === 'function' ? i18nTranslate(s.label) : s.label;
        d.append(element('p', label + ' · ' + (n < 10 ? '— (' + n + ')' : hits + ' / ' + n + ' · ' + Math.round(100*hits/n) + '%')));
      }
    }
    if (peers.length) d.append(fold(t('Inspect comparison records','비교 대상 확인') + ' · ' + peers.length, box => more(box, peers, historyRow)));
  }

  function timeline(c) {
    const events = [];
    if (c.openingDate) events.push([c.openingDate, t('Bids opened','개찰')]);
    const versions = c.amountChanges?.length ? c.amountChanges : [[c.date,c.amount]];
    versions.forEach(([date,v],i) => events.push([date || '—', i ? t('Version','버전') + ' ' + (i+1)
      : c.firstChangeOnly ? t('First observed change','최초 관측 변경') : t('Signed','계약 체결'), amount(v)]));
    return events;
  }
  function guidance(signals) {
    const tips = {
      competition: t('Check eligibility restrictions, excluded offers and reasons in the opening record.', '참가 자격 제한과 무효 입찰 사유를 확인하세요.'),
      cover: t('Compare losing prices, lots and re-bids against the estimate.', '예정가격과 탈락 가격을 분류별·재입찰별로 비교하세요.'),
      price: t('Verify the reserve price, award floor and evaluation formula.', '예정가격·낙찰하한율·평가 산식을 확인하세요.'),
      timing: t('Check extensions, holidays and the award approval dates.', '연장·공휴일·낙찰 승인일을 확인하세요.'),
      plan: t('Match notices to plan lines and check reasons for separate lots.', '계획 항목과 공고를 대조하고 분할 사유를 확인하세요.'),
      spec: t('Read the objections and compare the revised specifications.', '이의 제기와 변경된 규격서를 비교하세요.'),
      concentration: t('Check repeat awards against available suppliers and framework terms.', '공급 가능 업체와 기본계약 조건을 확인하세요.'),
      execution: t('Compare change orders with the original scope and quantities.', '변경 내역과 최초 범위·수량을 비교하세요.')
    };
    return [...new Set(signals.map(s => tips[s.family]).filter(Boolean))];
  }
  function record(c, signals, full, built) {
    const box = element('div', null, 'kr-tools');
    box.dataset.noI18n = '';
    const notice = /^[A-Z0-9]{8,20}$/.test(c.noticeId) ? c.noticeId : null;
    const events = timeline(c);
    const tips = guidance(signals);
    if (c.amountChanges?.length) tips.push(...guidance([{family:'execution'}]));
    box.append(button(t('Add to investigation','조사에 추가'), () => show({
      id:c.id, buyerId:c.buyerId, buyer:c.buyer, supplier:c.supplier, brn:koreaFirm(c), notice,
      subject:c.description, built, events, scope:scope(full), signals:signals.map(s => s.id + ' · ' + s.label),
      offsets:evidenceAgainst(c).filter(s=>s.counts).map(s=>s.id + ' · ' + s.weight),
      unchecked:getScoreBreakdown(c).unchecked,
      index:formatIndex(getScoreBreakdown(c)), method:SCORE_VERSION,
      sources:[...new Set([safeSource(c.source), ...(notice ? [tenderURL(notice)] : [])].filter(Boolean))]
    })));
    box.append(fold(t('Timeline & verification','이력 및 검증'), d => {
      const list = element('ol', null, 'kr-events');
      for (const event of events) list.append(element('li', event.join(' · ')));
      d.append(list);
      if (safeSource(c.source)) d.append(sourceLink(c.source, t('Contract record','계약 원문')));
      if (!tips.length) tips.push(t('Verify the contract number, dates and amount against the published record.', '공개 원문에서 계약 번호·일자·금액을 확인하세요.'));
      for (const tip of new Set(tips)) d.append(element('p', tip));
    }), fold(t('Compare contracts','유사 계약 비교'), d => benchmark(d, c, full)));
    if (notice) box.append(fold(t('Bidders & notice documents','입찰자 및 공고 문서'), d => tenderView(d, [notice], koreaFirm(c))));
    return box;
  }

  function tenderView(container, ids, focus, supplierOnly = false) {
    const notices = [...new Set(ids.filter(Boolean))];
    if (!notices.length) return container.append(note(t('No linked notice.', '연결된 공고가 없습니다.')));
    const output = element('div');
    const load = button(t('Load public notices','공개 공고 불러오기') + ' · ' + notices.length, async () => {
      load.disabled = true;
      output.replaceChildren();
      const files = [], failed = [];
      for (const id of notices) {
        if (!container.isConnected || !container.open) break;
        try {
          const file = await fetchTender(id);
          if (file.notice !== id || !Array.isArray(file.versions)) throw Error('Notice mismatch');
          files.push({file, openings:koreaOpenings(file)});
        } catch { failed.push(id); }
        output.textContent = (files.length + failed.length) + ' / ' + notices.length;
      }
      load.disabled = false;
      output.replaceChildren(note(t('Loaded','불러옴') + ' ' + files.length + ' / ' + notices.length));
      if (failed.length) output.append(note(t('Unavailable','자료 없음') + ' · ' + failed.join(', ')));
      const openings = files.flatMap(f => f.openings);
      const names = new Map();
      for (const o of openings) for (const b of o.bids) if (b.bidder && (!names.has(b.bidder) || b.winnerName)) names.set(b.bidder, b.winnerName);
      const label = id => [names.get(id), id].filter(Boolean).join(' · ') || '—';
      if (supplierOnly && !names.has(focus)) {
        output.append(note(t('Supplier ID not found in the loaded openings. Co-participation is unknown.',
          '불러온 개찰 자료에서 업체 번호를 찾을 수 없어 공동 참여 여부를 알 수 없습니다.')));
      } else if (names.size) {
        const network = element('div');
        const select = element('select');
        select.setAttribute('aria-label', t('Focus bidder','기준 입찰자'));
        for (const id of supplierOnly ? [focus] : names.keys()) select.add(new Option(label(id), id));
        if (names.has(focus)) select.value = focus;
        const draw = () => {
          const links = koreaNeighbours(openings, select.value);
          network.replaceChildren(note(t('Shared notices in the same opening. Participation alone implies no affiliation. Only loaded files count.',
            '같은 개찰에 참여한 공고 수입니다. 공동 참여만으로 관계를 단정할 수 없습니다. 불러온 파일만 집계합니다.')));
          const matched = new Set(openings.filter(o => o.bids.some(b => b.bidder === select.value)).map(o => o.notice));
          network.append(note(t('Notices with this bidder', '해당 업체 참여 공고') + ' · ' + matched.size + ' / ' + files.length));
          if (!links.length) network.append(note(t('No other identified bidder in these openings.', '이 개찰에서 식별된 다른 입찰자가 없습니다.')));
          more(network, links, ([id,shared]) => {
            const row = element('div',null,'kr-edge');
            const meter = element('meter');
            meter.max = matched.size;
            meter.value = shared.size;
            row.append(meter, supplierOnly ? element('span', label(id) + ' · ' + shared.size)
              : button(label(id) + ' · ' + shared.size, () => { select.value = id; draw(); }));
            for (const n of shared) row.append(sourceLink(tenderURL(n), n));
            return row;
          });
        };
        select.onchange = draw;
        draw();
        output.append(element('h4',t('Bidder connections','공동 참여 이력')), supplierOnly ? element('strong',label(focus)) : select, network);
      }
      for (const {file, openings} of files) {
        output.append(element('h4', file.notice), sourceLink(pilot ? KOREA_BASE + '/t/' + file.notice + '.json' : tenderURL(file.notice), 'JSON'));
        if (safeSource(file.g2b)) output.append(' · ', sourceLink(file.g2b,'KONEPS'));
        for (const v of file.versions) {
          output.append(element('p',[v.bidNtceOrd,v.bidNtceDt,v.bidClseDt].filter(Boolean).join(' · ')));
          for (const a of v.attachments || []) if (safeSource(a.url)) output.append(sourceLink(a.url,a.name || a.url),element('br'));
        }
        if (!openings.length) output.append(note(t('Opening data unavailable.', '개찰 자료 없음')));
        for (const o of openings) {
          const title = [o.opened,t('Order','차수'),o.order,t('Lot','분류'),o.lot,t('Round','재입찰'),o.round,o.bids.length + t(' bids','건')].join(' · ');
          output.append(fold(title, box => more(box,o.bids,b => {
            const row = element('div', null, 'kr-bid');
            row.append(element('strong',label(b.bidder)), element('span', [b.winner ? t('Winner','낙찰') : '', b.rank ? '#' + b.rank : '', b.amount, b.submitted, b.status].filter(Boolean).join(' · ')));
            return row;
          },25)));
        }
      }
    });
    container.append(note(pilot ? t('Reads the local notice mirror.', '로컬 공고 자료를 읽습니다.') : t('Requests these notice IDs from the data host. No case notes are sent.', '자료 서버에 공고 번호를 요청합니다. 조사 메모는 전송하지 않습니다.')),load,output);
  }

  // Dossier references need to remain usable away from a localhost copy.
  function tenderURL(id) { return 'https://kr.contracts.lasu.dev/t/' + id + '.json'; }
  const fields = [
    ['hypothesis',t('Working hypothesis','가설')], ['evidence',t('Supporting evidence and references','근거와 출처')],
    ['against',t('Counterevidence and alternative explanations','반대 근거와 다른 설명')], ['questions',t('Open questions and next steps','추가 확인 사항')]
  ];
  function briefing(c) {
    return [c.name, new Date().toISOString(), t('Reviewer notes and public records. Signals prioritize review and establish no wrongdoing. Amounts are declarations.',
      '검토자 메모와 공개 기록입니다. 지표는 검토 순위이며 위법의 증거가 아닙니다. 금액은 공시 금액입니다.'),
      ...fields.map(([key,title]) => title + '\n' + (c[key] || '—')),
      ...c.records.map(r => [r.id, r.subject, [r.buyer,r.buyerId,r.supplier,r.brn,r.notice].filter(Boolean).join(' · '),
        r.scope, 'KONEPS · ' + (r.built || '—'), 'Index v' + r.method + ' · ' + r.index + ' · ' + r.signals.join(', '),
        t('Offsets','감점') + ' · ' + (r.offsets?.join(', ') || '—'),
        t('Unchecked families','미평가 지표군') + ' · ' + (r.unchecked?.join(', ') || '—'),
        ...r.events.map(event => event.join(' · ')), ...r.sources].join('\n'))].join('\n\n');
  }
  function show(pending) {
    const head = element('div',null,'dialog-head');
    const heading = element('h2',t('Investigations','조사'));
    heading.id = 'case-heading';
    head.append(heading,button(t('Close','닫기'),()=>dialog.close()));
    const body = element('div',null,'dialog-content kr-tools');
    dialog.replaceChildren(head,body);
    if (!dialog.open) dialog.showModal();
    const tools = element('div',null,'kr-actions');
    const name = element('input');
    name.placeholder = t('New investigation name','새 조사 이름');
    if (pilot) { name.spellcheck = false; name.autocomplete = 'off'; }
    name.maxLength = 100;
    name.setAttribute('aria-label',name.placeholder);
    const choose = element('select');
    choose.setAttribute('aria-label',heading.textContent);
    cases.forEach((c,i) => choose.add(new Option(c.name,i,false,c === active)));
    choose.onchange = () => { active = cases[choose.value]; show(pending); };
    if (cases.length) tools.append(choose);
    tools.append(name,button(t('Create','만들기'),()=>{
      if (!name.value.trim()) return name.focus();
      active = {version:1,name:name.value.trim(),records:[]};
      cases.push(active);
      changed();
      show(pending);
    },''));
    body.append(note(pilot ? t('Tab only. Save an encrypted file before closing. Use approved storage.', '현재 탭에서만 유지됩니다. 닫기 전에 승인된 저장소에 암호화 파일로 저장하세요.') : t('Tab only. Save an encrypted file before leaving. Review marks and private identity maps stay separate.', '현재 탭에만 저장됩니다. 나가기 전에 암호화 파일로 저장하세요. 검토 표시와 비공개 실명 정보는 별도입니다.')),tools);
    if (pending) {
      const row = element('p',pending.id + ' · ' + pending.subject + ' ');
      if (active) {
        if (active.records.some(r=>r.id===pending.id)) row.append(t('Already included','이미 포함됨'));
        else row.append(button(t('Add here','여기에 추가'),()=>{ active.records.push(pending); changed(); show(); },''));
      }
      body.append(row);
    }
    const files = fold(t('Save or open encrypted file','암호화 파일 저장 또는 열기'), d => {
      const password = element('input');
      password.type = 'password';
      password.autocomplete = 'new-password';
      password.placeholder = t('Passphrase · 12+ characters','암호 12자 이상');
      password.setAttribute('aria-label',password.placeholder);
      const file = element('input');
      file.type = 'file';
      file.accept = '.bidwatch';
      const status = note('');
      status.setAttribute('role','status');
      const transfer = async reading => {
        if (password.value.length < 12) { status.textContent = password.placeholder; return; }
        const target = active, revision = target && JSON.stringify(target);
        try {
          if (reading) {
            if (!file.files[0] || file.files[0].size > 10000000) throw Error();
            active = await caseFile(password.value,await file.files[0].arrayBuffer(),true);
            active.saved = true;
            cases.push(active);
            show(pending);
          } else {
            const blob = await caseFile(password.value,JSON.parse(revision));
            if (blob.size > 10000000) throw Error();
            download('investigation.bidwatch','application/octet-stream',blob);
            if (JSON.stringify(target) === revision) target.saved = true;
            if (cases.every(c=>c.saved)) window.removeEventListener('beforeunload', warn);
            status.textContent = t('Download requested. Keep the passphrase separately.','다운로드를 요청했습니다. 암호를 별도로 보관하세요.');
          }
          password.value = '';
        } catch { status.textContent = t('Check the file (10 MB max), passphrase and secure browser context.', '파일(최대 10MB)·암호·보안 연결을 확인하세요.'); }
      };
      d.append(password);
      if (active) d.append(button(t('Save encrypted copy','암호화 사본 저장'),()=>transfer(false)));
      d.append(element('br'),file,button(t('Open file','파일 열기'),()=>transfer(true)),status);
    });
    body.append(files);
    if (!active) return;
    const c = active;
    body.append(element('h3',c.name + ' · ' + c.records.length));
    if (c.records.length) body.append(note(t('Saved snapshots. Check imported references against the original records.', '저장 시점의 자료입니다. 가져온 출처는 원문과 대조하세요.')));
    more(body,c.records,r=>{
      const row = element('div',null,'kr-bid');
      const summary = r.id + ' · ' + r.subject;
      const loaded = rows().some(item=>item.id===r.id && item.dataFamily==='koneps');
      row.append(loaded ? button(summary,()=>{dialog.close();openDetail(r.id);}) : element('strong',summary));
      row.append(element('span',[r.buyer,r.supplier,r.brn].filter(Boolean).join(' · ')));
      for (const url of r.sources) if (safeSource(url)) row.append(sourceLink(url,new URL(url).hostname),' ');
      row.append(button(t('Remove','제외'),()=>{c.records.splice(c.records.indexOf(r),1);changed();show(pending);}));
      return row;
    });
    if (c.records.length) {
      body.append(fold(t('Combined timeline','통합 이력'),d=>{
        const events = c.records.flatMap(r=>r.events.map(event=>[...event,r.id])).sort((a,b)=>String(a[0]).localeCompare(String(b[0])));
        more(d,events,event=>element('p',event.join(' · ')));
      }),fold(t('Compare bidders across notices','공고별 입찰자 비교'), d=>tenderView(d,c.records.map(r=>r.notice),c.records[0].brn)));
    }
    for (const [key,label] of fields) {
      const field = element('label',label);
      const input = element('textarea');
      if (pilot) { input.spellcheck = false; input.autocomplete = 'off'; }
      input.rows = 2;
      input.value = c[key] || '';
      input.oninput = () => { c[key] = input.value; changed(); };
      field.append(input);
      body.append(field);
    }
    if (!pilot) body.append(button(t('Download plaintext briefing including notes','메모 포함 평문 보고서 다운로드'),()=>{
      download('PRIVATE-briefing.txt','text/plain;charset=utf-8',briefing(c));
    }));
  }
  menu.onclick = () => show();
  dialog.onclose = () => dialog.replaceChildren();
  return {record,profile};
}

// A localhost static server has no /t function. Mirror its indexed lookup without
// uploading notice IDs or falling back to a hosted data release.
async function localTender(id) {
  if (!/^[A-Z0-9]{8,20}$/.test(id)) throw Error('Invalid notice');
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(id)));
  const bucket = ((hash[0] * 256 + hash[1]) >> 3).toString(16).padStart(4,'0');
  const path = KOREA_BASE + '/tb/' + bucket;
  const index = await fetch(path + '.idx');
  if (!index.ok) throw Error('Index unavailable');
  const line = (await index.text()).split('\n').find(row => row.startsWith(id + '\t'));
  if (!line) throw Error('Notice unavailable');
  const [offset,length,start,size] = line.split('\t').slice(1).map(Number);
  const packed = size != null;
  const res = await fetch(path + (packed ? '.bin' : '.txt'), {headers:{Range:'bytes=' + offset + '-' + (offset+length-1)}});
  if (!res.ok) throw Error('Block unavailable');
  let bytes = new Uint8Array(await res.arrayBuffer());
  if (res.status === 200) bytes = bytes.subarray(offset,offset+length);
  if (packed) {
    const stream = new Response(bytes).body.pipeThrough(new DecompressionStream('gzip'));
    bytes = new Uint8Array(await new Response(stream).arrayBuffer()).subarray(start,start+size);
  }
  return JSON.parse(new TextDecoder().decode(bytes));
}
