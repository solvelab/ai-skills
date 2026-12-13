// By hand, after `./generate.sh`: claude plugin test plugins/learning   (needs the version named in the skill)
import { expect, test } from 'claude-code/testing'

const BAND = {
  plugin: 'ai-skills-learning',
  component: 'AbovePrompt',
  surface: 'desktop',
  props: {
    hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 30, bodyColumns: 90,
    scroll: { offset: 0, bodyRows: 30 }, view: {},
  },
} as const

const CARD = {
  paused: false, status: 'nível zero', lead: null, lines: ['hello = olá'], ask: 'Sua vez', options: ['thank you', 'hello'],
  question: { kind: 'item', item: 'hello' },
}

type Request = { action: string; answer?: string; question: unknown }

function ran(stdout: string, exitCode = 0) {
  return { value: { exitCode, stdout, stderr: exitCode ? 'broken' : '', isStdoutTruncated: false, isStderrTruncated: false } }
}

test('every control sends its action, with the question on screen', async ($, on) => {
  const sent: Request[] = []
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => ({ text: e.text }))
  on('process.hookEnv', () => ({ value: { CLAUDE_CODE_SESSION_ATTENDED: '1' } }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  on('process.run', (_, e) => {
    const request = JSON.parse(e.init?.stdin ?? '{}') as Request
    sent.push(request)
    return ran(JSON.stringify({ ...CARD, paused: request.action === 'pause', lead: request.answer ? '✅ Hello' : null }))
  })
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  const ui = await $.ui.mount(BAND)
  expect(await ui.find({ type: 'Text', text: /hello = olá/ })).toBeDefined()
  await ui.press({ key: 'option-hello' })
  expect(await ui.find({ type: 'Text', text: /✅ Hello/ })).toBeDefined()
  await ui.input({ key: 'answer', text: 'thank you' })
  await ui.input({ key: 'answer', text: '  ' })
  await ui.press({ key: 'menu' })
  await ui.press({ key: 'easier' })
  await ui.press({ key: 'menu' })
  await ui.press({ key: 'pause' })
  expect(await ui.find({ type: 'Text', text: /pausado/ })).toBeDefined()
  await ui.press({ key: 'resume' })
  await ui.press({ key: 'skip' })
  expect(await ui.find({ type: 'Text', text: /Sua vez/ })).toBeUndefined()
  expect(sent.map(({ action, answer }) => [action, answer])).toEqual([
    ['show', undefined], ['answer', 'hello'], ['answer', 'thank you'], ['easier', undefined], ['pause', undefined],
    ['resume', undefined], ['skip', undefined],
  ])
  expect(sent[0]?.question).toBe(null)
  expect(sent[1]?.question).toEqual(CARD.question)
  await ui.unmount()
})

for (const [name, attended, exitCode] of [['unattended', '0', 0], ['a script that fails', '1', 1]] as const) {
  test(`no card: ${name}`, async ($, on) => {
    let runs = 0
    on('session.start', (_, e) => ({ cwd: e.cwd }))
    on('process.hookEnv', () => ({ value: { CLAUDE_CODE_SESSION_ATTENDED: attended } }))
    on('ui.log', () => ({ value: undefined }))
    on('ui.render', ($, e) => {
      const { Text } = $.ui.resolve(e)
      return <Text>engine</Text>
    })
    on('process.run', () => {
      runs += 1
      return ran(JSON.stringify(CARD), exitCode)
    })
    await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
    const ui = await $.ui.mount(BAND)
    expect(await ui.find({ type: 'Text', text: /engine/ })).toBeDefined()
    expect(runs).toBe(attended === '0' ? 0 : 1)
    await ui.unmount()
  })
}
