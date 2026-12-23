import { test } from 'node:test'
import assert from 'node:assert/strict'
import { dispatchReview } from '../plugins/reflex-review.ts'

test('a retry after partial delivery and a repaired build reuse the same independent reviewers', async () => {
  const ids: Record<string, string> = {}
  const inbox: Record<string, string[]> = {}
  let fail = true
  const create = async () => {
    const id = `T-${Object.keys(inbox).length}`
    inbox[id] = []
    return id
  }
  const send = async (id: string, brief: string) => {
    if (fail && brief.startsWith('android:')) throw Error('offline')
    inbox[id].push(brief)
  }
  const run = (rev: string) => dispatchReview(['ios', 'android'], ids, create,
    async () => {}, send, host => `${host}:${rev}`)
  await assert.rejects(run('old'), /offline/)
  fail = false
  await run('new')
  assert.deepEqual(Object.values(inbox), [['ios:old', 'ios:new'], ['android:new']])
})
