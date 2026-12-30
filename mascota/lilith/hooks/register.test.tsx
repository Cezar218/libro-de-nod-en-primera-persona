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

test('cada respuesta suena con su grabación, y silenciada no', async ($, on) => {
  const played: string[] = []
  on('audio.play', (_, e) => {
    played.push(e.clip.asset ?? '')
    return { value: undefined } as never
  })
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await ui.press({ key: 'mimos' })
  await ui.press({ key: 'jugar' })
  await ui.press({ key: 'izquierda' })
  expect(played.slice(0, 2)).toEqual(['voz/mimos-01.wav', 'voz/juego-03.wav'])
  expect(played[2]).toMatch(/^voz\/juego-0[12]\.wav$/)
  await ui.press({ key: 'voz' })
  await ui.press({ key: 'mimos' })
  expect(played.length).toBe(3)
  await ui.press({ key: 'voz' })
  await ui.press({ key: 'mimos' })
  expect(played[3]).toBe('voz/mimos-03.wav')
  await ui.unmount()
})

test('sola se la oye poco: saludo, charla cada dos minutos y al dormirse', async ($, on) => {
  const clock = mock.clock(on)
  const played: string[] = []
  on('command.register', () => ({ value: { command: 'lilith' } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('audio.play', (_, e) => {
    played.push(e.clip.asset ?? '')
    return { value: undefined } as never
  })
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await clock.advance(110_000)
  expect(played).toEqual(['voz/presentacion-01.wav'])
  await clock.advance(30_000)
  expect(played.length).toBe(2)
  expect(played[1]).toMatch(/^voz\/charla-/)
  await clock.advance(600_000)
  expect(played.at(-1)).toBe('voz/dormida-01.wav')
  expect(played.length).toBeLessThan(8)
})
