import assert from 'node:assert/strict'
import { test } from 'node:test'
import { formatCell, headerLabel } from '../src/lib/json.ts'

test('evaluation tables use plain method names and metric headers', () => {
  assert.equal(formatCell('method', 'itemknn'), 'Item-kNN')
  assert.equal(formatCell('method', 'ease'), 'EASE')
  assert.equal(formatCell('method', 'itemknn_value_weighted'), 'Item-kNN + value weight (shipped)')
  assert.equal(headerLabel('p_at_10'), 'P@10')
  assert.equal(headerLabel('ci_low'), '95% CI low')
  assert.equal(headerLabel('ci_high'), '95% CI high')
  assert.equal(headerLabel('captured_share'), 'Captured share')
  assert.equal(headerLabel('recall_popularity'), 'Recall, Popularity')
  assert.equal(headerLabel('hit_rate'), 'Hit rate')
})
