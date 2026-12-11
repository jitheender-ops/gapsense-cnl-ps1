import assert from 'node:assert/strict'
import { test } from 'node:test'
import { cardGap, classify, diagnose } from '../src/lib/diagnose.ts'
import type { Account360, Card } from '../src/lib/types.ts'

// Sai Secure Systems as the demo world has it on 8 Dec 2026 (trimmed to the fields the diagnosis reads).
const slots = ['ip_camera', 'nvr', 'storage_hdd', 'poe_switch', 'display', 'ups', 'cabling', 'amc', 'monitoring']
const sai = {
  party: { party_id: 'P000001', legal_name: 'Sai Secure Systems Pvt Ltd', opted_in: true },
  registrations: [{ gstin: '27AABCS4826M1Z0', sites: [{ site_id: 'S000001', name: 'Mumbai warehouse', city: 'Mumbai' }] }],
  source_accounts: [
    { src_id: 'BR-C00001', division: 'brand', raw_name: 'M/s Sai Secure Systems', raw_gstin: '27AABCS4326M1Z0', gstin_fix: '27AABCS4826M1Z0', match_method: null, match_score: 1 },
    { src_id: 'EN-C00001', division: 'enterprise', raw_name: 'SAI SECURE SYS PVT LTD', raw_gstin: null, gstin_fix: null, match_method: 'pan', match_score: 1 },
  ],
  categories: [
    { category: 'pc', bought: false, value_12m: 0 },
    { category: 'ip_camera', bought: true, value_12m: 246400 },
    { category: 'network_switch', bought: true, value_12m: 14000 },
    { category: 'amc', bought: false, value_12m: 0 },
    { category: 'monitoring', bought: false, value_12m: 0 },
    { category: 'rack', bought: false, value_12m: 0 },
  ],
  projects: [
    {
      project_id: 'PRJ1', end_customer: 'Andheri office', site_desc: 'office, 3 floors, 40 cameras, 30-day recording',
      template: 'surveillance', status: 'registered', expires_at: '2027-03-01', x_of_n: '6 of 9',
      coverage: slots.map((slot, i) => ({ slot, owned: i < 6 })),
    },
  ],
  subscriptions: [
    { sub_id: 'S1', kind: 'licence', product_name: 'Kaspersky', expiry_date: '2025-12-29', days_to_expiry: -344, reseller_id: null, value: 1 },
    { sub_id: 'S2', kind: 'licence', product_name: 'Kaspersky', expiry_date: '2026-12-29', days_to_expiry: 21, reseller_id: null, value: 1 },
  ],
  credit: { status: 'ok', unused_limit: 1, overdue_days: 0 },
  open_cards: [
    { rec_id: 'R1', engine: 'solution_gap', project_id: 'PRJ1', est_gp: 40460, state: 'created', category: 'cabling + amc', product_name: 'Cable', reason_text: '', facts: { slot: 'cabling+amc' }, guardrail_flags: [], overdue: false },
    { rec_id: 'R2', engine: 'cross_sell', project_id: null, est_gp: 37200, state: 'created', category: 'pc', product_name: 'Workstation', reason_text: 'r', qty: 2, facts: { capped_from_qty: 7 }, guardrail_flags: ['exposure_capped'], overdue: false },
  ],
} as unknown as Account360

test('the note picks the kind of gap, on whole words', () => {
  assert.equal(classify('Cameras at the Andheri office stopped recording at night')[0].kind, 'site')
  assert.equal(classify('Their antivirus licence runs out this month')[0].kind, 'renewal')
  assert.equal(classify('Brand division invoices show a different GSTIN')[0].kind, 'records')
  assert.deepEqual(classify('The company wants a call'), []) // "pan" inside "company" is not a hit
})

test('a site gap lists the missing parts, the card profit and a time to close', () => {
  const d = diagnose(sai, 'cameras not recording at night')
  assert.equal(d.main.kind, 'site')
  const g = d.main.gaps[0]
  assert.equal(g.title, 'Andheri office: add cabling, AMC and monitoring')
  assert.equal(g.gp, 40460)
  assert.equal(g.estimate.label, 'About 7 business days') // contact 1 + quote 1 + delivery 2 + cabling 3 floors
})

test('renewal ignores the lapsed licence that was renewed, and records fixes take minutes', () => {
  const r = diagnose(sai, 'licence expiring').main
  assert.deepEqual(r.gaps.map((g) => g.estimate.deadline), ['Must finish within 21 days'])
  const rec = diagnose(sai, 'GST mismatch on invoices').main
  assert.deepEqual(rec.gaps.map((g) => g.title), ['Enterprise division record has no GSTIN', 'Brand division record not joined'])
  assert.equal(rec.gaps[1].estimate.label, 'About 10 minutes')
})

test('with no clear words it falls back to what the data shows and lists the rest', () => {
  const d = diagnose(sai, 'hello')
  assert.equal(d.fromWords, false)
  assert.ok(d.others.length >= 2)
})

test('a Today card gets its kind and the same time to close as the account view', () => {
  const site = cardGap({ engine: 'solution_gap', category: 'cabling + amc', facts: { slot: 'cabling+amc', cameras: 40 } } as unknown as Card)
  assert.equal(site.kind, 'site')
  assert.equal(site.estimate.label, 'About 7 business days') // 40 cameras ≈ 3 days of cabling, as 3 floors
  const amcOnly = cardGap({ engine: 'solution_gap', category: 'amc', facts: { slot: 'amc', cameras: 44 } } as unknown as Card)
  assert.equal(amcOnly.estimate.label, 'About 3 business days') // services only: contact, quote, start
  const renewal = cardGap({ engine: 'renewal', category: 'endpoint_security', facts: { days_left: 42 } } as unknown as Card)
  assert.deepEqual([renewal.kind, renewal.estimate.label, renewal.estimate.deadline], ['renewal', 'About 1 business day', 'Must finish within 42 days'])
  assert.equal(cardGap({ engine: 'cross_sell', category: 'pc', facts: {} } as unknown as Card).estimate.label, 'About 4 business days')
})

test('it also finds undesigned locations, missing companions, credit cuts and missed follow-ups', () => {
  const site = diagnose(sai, 'cameras').main.gaps.map((g) => g.title)
  assert.ok(site.includes('Mumbai warehouse: no site design on file'))
  assert.equal(diagnose(sai, 'cameras').main.gaps[1].estimate.label, 'About 2 business days') // visit 1 + survey 1 + 10 minutes
  const grow = diagnose(sai, 'expanding').main.gaps.map((g) => g.title)
  // AMC is already on a card; monitoring and rack are not
  assert.deepEqual(grow, ['Offer Workstation', 'Ask about monitoring', 'Ask about rack'])
  const pay = diagnose(sai, 'credit limit').main.gaps
  assert.equal(pay[0].title, 'Workstation: order cut to fit credit')
  const quiet = { ...sai, party: { ...sai.party, opted_in: false }, open_cards: sai.open_cards.map((c) => ({ ...c, overdue: true })) } as Account360
  const reach = diagnose(quiet, 'customer says no reply from us').main
  assert.equal(reach.kind, 'reach')
  assert.deepEqual(reach.gaps.map((g) => g.title), ['2 follow-ups past due', 'Not opted in to messages'])
  assert.equal(reach.gaps[0].estimate.label, 'About 60 minutes')
})
