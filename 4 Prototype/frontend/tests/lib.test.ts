import assert from 'node:assert/strict'
import { test } from 'node:test'
import { addBusinessDays, formatCr, formatINR, formatINRShort, formatPct, toISODate } from '../src/lib/format.ts'
import { checkGstin, firstDiff, gstinCheckChar } from '../src/lib/gstin.ts'
import { minDetectableLift, sampleSizePerGroup } from '../src/lib/power.ts'

test('INR uses Indian grouping, lakh and crore', () => {
  assert.equal(formatINR(100000), '₹1,00,000')
  assert.equal(formatINR(48000), '₹48,000')
  assert.equal(formatINRShort(480000), '₹4.8 lakh')
  assert.equal(formatINRShort(11500000), '₹1.15 Cr')
  assert.equal(formatCr(-0.04), '−₹0.04 Cr')
})

test('GSTIN check character matches the published sample and catches a typo', () => {
  assert.equal(gstinCheckChar('09AAAUP8175A1Z'), 'G')
  assert.deepEqual(checkGstin('09AAAUP8175A1ZG'), { ok: true })
  const bad = checkGstin('09AAAUP8157A1ZG') // adjacent swap
  assert.equal(bad.ok, false)
  assert.equal(firstDiff('09AAAUP8157A1ZG', '09AAAUP8175A1ZG'), 9)
})

test('power calculation reproduces the deck: 2,943 for 15% relative, 25,582 for 5%', () => {
  assert.equal(sampleSizePerGroup(0.2, 0.15), 2943)
  assert.equal(sampleSizePerGroup(0.2, 0.05), 25582)
  assert.ok(Math.abs(minDetectableLift(2943, 0.2) - 0.15) < 0.001)
})

test('business days skip weekends', () => {
  // Fri 11 Dec 2026 + 7 business days = Tue 22 Dec 2026
  assert.equal(toISODate(addBusinessDays(new Date(2026, 11, 11), 7)), '2026-12-22')
})

test('site parser reads the deck A0 description', async () => {
  const { parseSite } = await import('../src/lib/site.ts')
  assert.deepEqual(parseSite('Office, 3 floors, 40 cameras, 30-day recording, government site'), {
    site_type: 'office',
    floors: 3,
    cameras: 40,
    retention_days: 30,
    government: true,
  })
  assert.equal(parseSite('warehouse with 12 cams').government, false)
})

test('humanize keeps trade acronyms', async () => {
  const { humanize } = await import('../src/lib/format.ts')
  assert.equal(humanize('poe_switches'), 'PoE switches')
  assert.equal(humanize('amc'), 'AMC')
  assert.equal(humanize('collect_first'), 'Collect first')
})

test('percentages are fractions: lifts above 100% are not misread', () => {
  assert.equal(formatPct(0.7247, 2), '72.47%')
  assert.equal(formatPct(1.0485, 2), '104.85%')
  assert.equal(formatPct(0.09, 1), '9%')
})

test('post-login redirect stays inside the app', async () => {
  const { safePath } = await import('../src/lib/api.ts')
  assert.equal(safePath('/accounts/AAFCS1234K'), '/accounts/AAFCS1234K')
  for (const bad of ['//evil.example', '/\\evil.example', 'https://evil.example', 'javascript:alert(1)', '/login', '', undefined, null])
    assert.equal(safePath(bad), null, String(bad))
})

test('site preview reads comma numbers and the same government words as the server', async () => {
  const { parseSite } = await import('../src/lib/site.ts')
  assert.equal(parseSite('Campus with 1,200 cameras on 6 flors').cameras, 1200)
  assert.equal(parseSite('Campus with 1,200 cameras on 6 flors').floors, 6)
  assert.equal(parseSite('Police station, 20 camras').government, true)
  assert.equal(parseSite('Police station, 20 camras').cameras, 20)
})

test('a GSTIN typed with spaces or dashes is checked, not refused', () => {
  assert.deepEqual(checkGstin('09 AAAUP 8175A1ZG'), { ok: true })
  assert.deepEqual(checkGstin('09-aaaup-8175a1zg'), { ok: true })
})

test('site preview reads English number words and godown, like the server', async () => {
  const { parseSite, wordsToDigits } = await import('../src/lib/site.ts')
  assert.deepEqual(parseSite('godown with forty five camras, 2 flors'), {
    site_type: 'warehouse',
    floors: 2,
    cameras: 45,
    retention_days: null,
    government: false,
  })
  assert.equal(parseSite('Logistics hub, one hundred and twenty cameras').cameras, 120)
  assert.equal(parseSite('Clinic with twelve cams on three floors').site_type, 'hospital')
  assert.equal(parseSite('Clinic with twelve cams on three floors').floors, 3)
  assert.equal(wordsToDigits('two three'), '2 3')
  assert.equal(parseSite('College campus, 30 cameras').cameras, 30)
})
