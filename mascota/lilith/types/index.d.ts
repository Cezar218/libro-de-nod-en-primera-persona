export type Mood = 'calm' | 'love' | 'worry' | 'asleep'
export type Pet = {
  mood: Mood
  line: string
  frame: number
  /** The frame at which she last spoke. */
  spokeAt: number
  /** The frame of the last thing the person or the session did. */
  touchedAt: number
  /** How many lines she has said, which varies the next one. */
  said: number
  isWorking: boolean
  isPlaying: boolean
  isHidden: boolean
  /** Her lines are only written. */
  isMuted: boolean
  cuddles: number
  wins: number
}

declare module 'claude-code' {
  interface PluginState {
    lilith: { pet: Shaped<Pet> }
  }
}
