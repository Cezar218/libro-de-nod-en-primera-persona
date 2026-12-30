import { expect, mock, test } from 'claude-code/testing'

const BAND = {
  plugin: 'lilith',
  component: 'AbovePrompt',
  props: {
    hasSurvey: false,
    isCollapsed: false,
    isWorking: false,
    maxRows: 12,
    bodyColumns: 40,
    scroll: { offset: 0, bodyRows: 12 },
    view: {},
  },
} as const

const SURFACES = ['terminal', 'desktop', 'vscode', 'mobile'] as const

test('mimos, juego y esconder en cada superficie', async $ => {
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...BAND, surface })
    await ui.press({ key: 'mimos' })
    expect(await ui.find({ type: 'Text', text: /♥ [1-9]/ })).toBeDefined()
    await ui.press({ key: 'jugar' })
    await ui.press({ key: 'derecha' })
    expect(await ui.find({ type: 'Text', text: /granada para ti|la mitad/ })).toBeDefined()
    expect(await ui.find({ key: 'mimos' })).toBeDefined()
    await ui.unmount()
  }
  const ui = await $.ui.mount({ ...BAND, surface: 'mobile' })
  await ui.press({ key: 'esconder' })
  expect(await ui.find({ key: 'mimos' })).toBeUndefined()
  await ui.unmount()
})

test('habla sola, consuela un error y se adormece', async ($, on) => {
  const clock = mock.clock(on)
  on('command.register', () => ({ value: { command: 'lilith' } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: 'x', isError: true }) as never)
  await $.session.start({ cwd: '/', surface: 'mobile', isInteractive: true })
  const ui = await $.ui.mount({ ...BAND, surface: 'mobile' })
  const line = async () => (await ui.find({ type: 'Text', text: /«/ }))?.text
  const first = await line()
  await clock.advance(15_000)
  const second = await line()
  expect(second).not.toBe(first)
  await clock.advance(15_000)
  expect(await line()).not.toBe(second)
  await $.tool.call({ tool: 'Bash', command: 'false' })
  expect(await ui.find({ type: 'Text', text: /O O/ })).toBeDefined()
  await clock.advance(620_000)
  expect(await line()).toMatch(/Zzz/)
  await ui.unmount()
})

test('/lilith habla, y contesta aunque no haya sonido', async ($, on) => {
  const played: unknown[] = []
  let isBroken = false
  on('audio.play', (_, e) => {
    played.push(e.clip)
    if (isBroken) throw new Error('sin sonido')
    return { value: undefined } as never
  })
  const call = () => $.command.run({ command: 'lilith', args: '' } as never)
  expect((await call())?.text).toMatch(/Ya estoy aquí/)
  expect(played).toEqual([{ asset: 'voz/saludo.wav' }])
  isBroken = true
  expect((await call())?.text).toMatch(/Ya estoy aquí/)
  expect(played.length).toBe(2)
})
