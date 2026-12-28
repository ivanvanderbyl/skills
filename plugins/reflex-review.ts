import type { PluginAPI, ThreadID } from '@ampcode/plugin'
import { execFileSync } from 'node:child_process'
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises'
import { join } from 'node:path'

export const description = 'Dispatch independent Reflex platform reviews against one pushed commit and checklist.'

export async function dispatchReview<T extends string>(hosts: string[], ids: Record<string, T>, create: () => Promise<T>,
  save: () => Promise<void>, send: (id: T, brief: string) => Promise<void>, brief: (host: string) => string) {
  for (const host of hosts) {
    if (!Object.hasOwn(ids, host)) {
      ids[host] = await create()
      await save()
    }
    await send(ids[host], brief(host))
  }
}

type Item = { id: string; title: string; apps: Record<string, { id: string; state: string }[]>; checks: Record<string, string> }
type Assignment = { item: string; sha: string; checklist: string; ids: Record<string, ThreadID> }

export default function (amp: PluginAPI) {
  if (!amp.system.workspaceRoot) return
  const cwd = amp.helpers.filePathFromURI(amp.system.workspaceRoot)
  const cache = amp.system.cacheDirectory
  const path = (id: ThreadID) => join(cache, `${id}.json`)
  async function load(id: ThreadID): Promise<Assignment | undefined> {
    try { return JSON.parse(await readFile(path(id), 'utf8')) }
    catch (error) { if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error }
  }
  const git = (...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim()
  const items = (): Item[] => JSON.parse(execFileSync('python3', [
    '.agents/skills/reflex-pattern/scripts/reflex_state.py', 'next', '--repo', '.',
  ], { cwd, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 })).matrix

  amp.registerCommand('review-platforms', { title: 'Review platforms', category: 'Reflex', description }, async ctx => {
    const parent = ctx.thread
    if (!parent) return ctx.ui.notify('Open the coordinator thread in the Reflex project first.')
    const branch = git('branch', '--show-current')
    const sha = git('rev-parse', 'HEAD')
    if (!branch || git('status', '--porcelain') || git('ls-remote', '--heads', 'origin', `refs/heads/${branch}`).split('\t')[0] !== sha)
      return ctx.ui.notify('Commit and push the integration build and checklist to the same branch name on origin first.')
    const board = items().filter(row => Object.keys(row.apps).length)
    if (!board.length) return ctx.ui.notify('No Reflex items have platform checks.')
    const choice = await ctx.ui.select({ title: 'Which item needs independent review?', options: board.map(row => `${row.id}: ${row.title}`) })
    const item = board.find(row => `${row.id}: ${row.title}` === choice)
    if (!item) return
    const manifest = JSON.parse(await readFile(join(cwd, '.reflex/manifest.json'), 'utf8'))
    const files = git('ls-tree', '-r', '--name-only', sha, '--', manifest.paths.runs).split('\n').filter(s => s.endsWith('.md')).reverse()
    if (!files.length) return ctx.ui.notify('Commit a Reflex run record containing the shared checklist and reference captures first.')
    const checklist = await ctx.ui.select({ title: 'Which run contains the checklist, fixtures and reference captures?', options: files })
    if (!checklist) return
    const hosts = Object.keys(item.apps)
    if (!await ctx.ui.confirm({ title: 'Start or resume independent platform reviews?', requireHuman: true,
      message: `${item.id}: ${item.title}\n\n${hosts.join(', ')} on ${branch} at ${sha}\n\nChecklist: ${checklist}` })) return
    const state: Assignment = { item: item.id, sha, checklist, ids: (await load(parent.id))?.ids ?? {} }
    const save = async () => {
      await mkdir(cache, { recursive: true })
      await writeFile(path(parent.id) + '.tmp', JSON.stringify(state), { mode: 0o600 })
      await rename(path(parent.id) + '.tmp', path(parent.id))
    }
    await save()
    const agent = await parent.agent()
    await dispatchReview(hosts, state.ids, async () => (await agent.createThread({ parentThreadID: parent.id, executor: 'orb' })).id,
      save, (id, content) => amp.threads.get(id).appendUserMessage({ type: 'user-message', content }), host =>
        `Independently review ${item.id}: ${item.title} on ${host}. Fetch origin branch ${branch} in this project and verify that you are testing commit ${sha}. Use the reflex-pattern skill and ${checklist} at that commit for the fixture, starting state, inputs, reference captures and accepted differences. Exercise the integrated app. Compare interaction, visuals, animation and visual effects. If an input, capture or device is unavailable, report the affected checks as blocked. Do not implement fixes, change the ledger or start other threads. Use send_thread_message to report to ${parent.id}: for each check give the observed result, revision and evidence link, and reproduction for any mismatch. Make the report understandable without earlier messages.`)
    await ctx.ui.notify(`Sent ${item.id} to ${hosts.map(host => `${host}: ${state.ids[host]}`).join(', ')}.`)
  })

  amp.on('agent.start', async event => {
    const state = await load(event.thread.id)
    if (!state) return
    const row = items().find(row => row.id === state.item)
    const reviewers = Object.entries(row?.apps ?? {}).map(([host, cells]) =>
      `${host}: ${state.ids[host] ?? 'no reviewer'}; ${cells.map(cell => `${cell.id} ${cell.state}`).join(', ')}`)
    return { message: { content: `Reflex review ${state.item}, last requested revision ${state.sha}, checklist ${state.checklist}. Current local board: ${reviewers.join('; ') || 'item unavailable'}. Other checks: ${JSON.stringify(row?.checks ?? {})}. Dispatch is not a receipt. Compare independent evidence on the same revision, send mismatches to implementers and request rechecks. Keep only the latest result per cell in .reflex.` } }
  })
}
