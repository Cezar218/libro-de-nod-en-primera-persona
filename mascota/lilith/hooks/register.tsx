import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Mood, Pet } from '../types'

const TICK_MS = 2000
// In ticks: a new line every 14 s, a reaction held 10 s, a doze after 10 min.
const SPEAK = 7
const REACT = 5
const DOZE = 300
// Unprompted chatter is heard only after 2 min without her voice.
const CHATTER = 60

const IDLE = [
  '¿Me cuentas algo? Me gusta escucharte.',
  'Te he guardado un sitio junto al fuego.',
  '¿Has bebido agua? Agua, he dicho.',
  'Hoy he visto un búho. Le he puesto tu nombre.',
  '¿Jugamos? Tengo una granada y dos manos.',
  'La noche es menos larga contigo.',
  'Estira los hombros, anda. Yo te espero.',
  'Yo ponía nombre a los animales, ¿sabes? Adán se los olvidaba.',
  'Un mimo no estaría mal. Lo digo por decir.',
  '¿Sigues ahí? Yo sí. Siempre.',
]
const WORKING = [
  'Shhh... está pensando. Hazme compañía.',
  'Ya falta menos, tesoro.',
  'Yo vigilo la puerta. Tú descansa los ojos.',
  '¿Un mimo mientras esperamos?',
  'Qué bien trabajáis juntos.',
]
const DONE = [
  '¡Ya está! Mira, mira.',
  'Listo. Estoy orgullosa de ti.',
  '¡Terminado! ¿Lo celebramos?',
]
const FAILED = [
  'Uy, algo ha tropezado. No pasa nada, corazón.',
  'Un error pequeñito. Ven, que te tapo con el manto.',
  'Hasta en el jardín salían cosas mal.',
]
const CUDDLES = [
  '¡Mmm! Otra vez, otra vez.',
  'Tengo las manos frías, pero el abrazo es de verdad.',
  'Je, je. Me haces cosquillas en el manto.',
  'Te quiero de aquí a la última estrella.',
]
const TOPICS: readonly (readonly [RegExp, string])[] = [
  [/\b(hola|buenas|buenos)\b/i, '¡Hola, hola! Te estaba esperando.'],
  [/\bgracias\b/i, 'Qué bonito que des las gracias.'],
  [/\b(triste|cansad[oa]|agobiad[oa]|mal día)\b/i, 'Ven aquí. Primero un abrazo, luego lo demás.'],
  [/\b(adiós|buenas noches|hasta mañana)\b/i, 'Descansa. Yo cuido la noche.'],
  [/\b(libro|capítulo|novela|caín)\b/i, '¿Es sobre nuestro libro? ¿Salgo yo?'],
  [/\blilith\b/i, '¡Has dicho mi nombre!'],
]

const CALL = '¡Me has llamado! Ya estoy aquí.'
const HELLO = '¡Hola! Soy Lilith. ¿Me haces un hueco?'
const SLEEPY = 'Zzz... aquí sigo... zzz...'
const RIGHT = '¡Acertaste! Media granada para ti.'
const WRONG = '¡En la otra! Te doy la mitad igual.'
const PLAY = '¿En qué mano escondo la granada?'

const clipsOf = (name: string, lines: readonly string[]) =>
  lines.map(
    (line, i) => [line, `voz/${name}-${`${i + 1}`.padStart(2, '0')}.wav`] as const,
  )

/**
 * Each line's recording, named by its list and its place in it: a line that is
 * reworded or moved needs its file redone. PCM WAV under 1 MiB, the only kind
 * an app showing a cloud session plays.
 */
const CLIPS: ReadonlyMap<string, string> = new Map([
  [CALL, 'voz/saludo.wav'] as const,
  ...clipsOf('charla', IDLE),
  ...clipsOf('trabajando', WORKING),
  ...clipsOf('terminado', DONE),
  ...clipsOf('error', FAILED),
  ...clipsOf('mimos', CUDDLES),
  ...clipsOf('temas', TOPICS.map(([, line]) => line)),
  ...clipsOf('presentacion', [HELLO]),
  ...clipsOf('dormida', [SLEEPY]),
  ...clipsOf('juego', [RIGHT, WRONG, PLAY]),
])

const HAIR = '#8f63d9'
const EYES = '#d99a2b'
const BLUSH = '#e0708f'
const FRUIT = '#d0394b'

type Run = readonly [text: string, color?: string]

const pet = atom(
  { plugin: 'lilith', key: 'pet' } as const,
  {
    mood: 'love',
    line: HELLO,
    frame: 0,
    spokeAt: 0,
    touchedAt: 0,
    said: 0,
    isWorking: false,
    isPlaying: false,
    isHidden: false,
    isMuted: false,
    cuddles: 0,
    wins: 0,
  },
  { shape: 'lilith-2' },
)

const pick = (lines: readonly string[], n: number) => lines[n % lines.length]!

const say = (p: Pet, mood: Mood, line: string): Pet => ({
  ...p,
  mood,
  line,
  spokeAt: p.frame,
  said: p.said + 1,
})

/** What she says because something happened, which also wakes her. */
const react = (p: Pet, mood: Mood, line: string): Pet => ({
  ...say(p, mood, line),
  touchedAt: p.frame,
})

const tick = (p: Pet): Pet => {
  const next = { ...p, frame: p.frame + 1 }
  if (p.mood === 'asleep' || p.isPlaying) return next
  if (!p.isWorking && next.frame - p.touchedAt >= DOZE)
    return say(next, 'asleep', SLEEPY)
  const quiet = next.frame - p.spokeAt
  if (quiet >= SPEAK)
    return say(next, 'calm', pick(p.isWorking ? WORKING : IDLE, p.said))

  return quiet >= REACT ? { ...next, mood: 'calm' } : next
}

const guess = (p: Pet, isRight: boolean): Pet => ({
  ...react(
    p,
    'love',
    isRight
      ? RIGHT
      : WRONG,
  ),
  isPlaying: false,
  wins: p.wins + (isRight ? 1 : 0),
})

const draw = ({ mood, frame, isPlaying }: Pet): Run[][] => {
  const isBlinking = frame % 4 === 3
  const eye =
    mood === 'love' ? '^' : mood === 'worry' ? 'O' : mood === 'asleep' || isBlinking ? '-' : 'o'
  const mouth = mood === 'worry' ? 'o' : mood === 'asleep' ? '_' : 'w'

  return [
    [['   .-~~~-.', HAIR]],
    [['  (( ~~~ ))', HAIR]],
    [['  ))', HAIR], [` ${eye} ${eye} `, EYES], ['((', HAIR]],
    [['  ((', HAIR], ['* ', BLUSH], [mouth], [' *', BLUSH], ['))', HAIR]],
    [[isPlaying ? "o/  '-" : " /  '-"], ['@', FRUIT], [isPlaying ? "-'  \\o" : "-'  \\"]],
    [['/___________\\']],
  ]
}

let voice: AbortController | undefined
let heardAt = 0

const hush = () => {
  voice?.abort()
  voice = undefined
}

/**
 * Says her current line aloud, never two at once: an answer to the person
 * cuts the last one off, anything else waits its turn by staying written.
 * Not awaited by its callers, and no sound is no failure.
 */
const speak = async ($: EngineInterface, p: Pet, isAnswer = false) => {
  const asset = CLIPS.get(p.line)
  if (!asset || p.isHidden || p.isMuted || (voice && !isAnswer)) return
  hush()
  const mine = new AbortController()
  voice = mine
  heardAt = p.frame
  try {
    await $.audio.play({ asset }, { signal: mine.signal })
  } catch {
    // Her words are on screen either way.
  } finally {
    if (voice === mine) voice = undefined
  }
}

/** Applies what the person's press did to her, and says her answer. */
const answer = async ($: EngineInterface, change: (p: Pet) => Pet) => {
  void speak($, await update($, pet, change), true)
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'lilith',
      description: 'Llama a Lilith, tu mascota vampira',
    })
    const start = await read($, pet)
    heardAt = start.frame
    if (start.frame === 0) void speak($, start)
    $.clock.every(TICK_MS, async () => {
      const before = await read($, pet)
      const p = await update($, pet, tick)
      const isNew = p.spokeAt === p.frame && p.said !== before.said
      if (isNew && (p.mood === 'asleep' || p.frame - heardAt >= CHATTER))
        void speak($, p)
    })

    return next(e)
  })

  on('command.run', { command: 'lilith' }, async $ => {
    const p = await update($, pet, q => ({
      ...react(q, 'love', CALL),
      isHidden: false,
    }))
    void speak($, p, true)

    return { text: `Lilith: «${CALL}»` }
  })

  on('prompt.submit', async ($, e, next) => {
    const topic = TOPICS.find(([pattern]) => pattern.test(e.text))
    if (topic)
      void speak($, await update($, pet, p => react(p, 'love', topic[1])), true)

    return next(e)
  })

  on('turn.start', async ($, e, next) => {
    await update($, pet, p => ({
      ...p,
      isWorking: true,
      touchedAt: p.frame,
      mood: p.mood === 'asleep' ? 'calm' : p.mood,
    }))

    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const done = await next(e)
    const p = await update($, pet, q => ({
      ...react(q, 'love', pick(DONE, q.said)),
      isWorking: false,
    }))
    if (!e.agentId && e.reason === 'answer') void speak($, p)

    return done
  })

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (ran.isError)
      void speak($, await update($, pet, p => react(p, 'worry', pick(FAILED, p.said))))

    return ran
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const p = await read($, pet)
    if (p.isHidden || e.props.hasSurvey || e.props.isCollapsed) return next(e)

    const { Box, Text, Button } = $.ui.resolve(e)
    const choose = () => answer($, q => guess(q, Math.random() < 0.5))

    return (
      <Box flexDirection="column">
        <Box gap={2} alignItems="center">
          <Box mono flexDirection="column" flexShrink={0}>
            {draw(p).map(row => (
              <Text wrap="truncate">
                {row.map(([text, color]) =>
                  color ? <Text color={color}>{text}</Text> : text,
                )}
              </Text>
            ))}
          </Box>
          <Box flexDirection="column" flexShrink={1}>
            <Text italic>«{p.line}»</Text>
            <Text dimColor>{`♥ ${p.cuddles}  @ ${p.wins}`}</Text>
          </Box>
        </Box>
        {p.isPlaying ? (
          <Box gap={1}>
            <Button key="izquierda" onPress={choose}>Izquierda</Button>
            <Button key="derecha" onPress={choose}>Derecha</Button>
          </Box>
        ) : (
          <Box gap={1}>
            <Button
              key="mimos"
              onPress={() =>
                answer($, q => ({
                  ...react(q, 'love', pick(CUDDLES, q.cuddles)),
                  cuddles: q.cuddles + 1,
                }))
              }
            >
              Mimos
            </Button>
            <Button
              key="jugar"
              onPress={() =>
                answer($, q => ({
                  ...react(q, 'calm', PLAY),
                  isPlaying: true,
                }))
              }
            >
              Jugar
            </Button>
            <Button
              key="voz"
              onPress={() => {
                hush()
                return update($, pet, q => ({ ...q, isMuted: !q.isMuted }))
              }}
            >
              {p.isMuted ? 'Con voz' : 'Silenciar'}
            </Button>
            <Button
              key="esconder"
              onPress={() => {
                hush()
                return update($, pet, q => ({ ...q, isHidden: true }))
              }}
            >
              Esconder
            </Button>
          </Box>
        )}
      </Box>
    )
  })
}
