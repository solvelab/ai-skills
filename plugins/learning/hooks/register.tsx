// The card of the english-coach skill, drawn above the prompt. Nothing here reaches the conversation, and no rule of
// the practice lives here: `english-coach.py` picks the exercise, grades the answer and keeps the progress.
import type { EngineInterface, Register } from 'claude-code'

type Action = 'show' | 'answer' | 'skip' | 'easier' | 'harder' | 'pause' | 'resume'

type Card = {
  paused: boolean
  status: string
  lead: string | null
  lines: string[]
  ask: string
  options: string[]
  question: unknown
}

let card: Card | null = null
let isHidden = false
let isMenuOpen = false
let isBusy = false

async function coach($: EngineInterface, action: Action, answer?: string): Promise<void> {
  if (isBusy || (action === 'answer' && !answer?.trim())) return
  isBusy = true
  try {
    const env = await $.process.hookEnv()
    if (env.CLAUDE_CODE_SESSION_ATTENDED === '0') return
    const { exitCode, stdout, stderr } = await $.process.run(
      ['python3', `${$.plugin.root}/skills/english-coach/references/english-coach.py`],
      { env, stdin: JSON.stringify({ action, question: card?.question ?? null, answer }), timeoutMs: 10_000 },
    )
    if (exitCode !== 0) throw new Error(stderr.trim())
    card = JSON.parse(stdout) as Card
    isHidden = action === 'skip'
    isMenuOpen = false
    $.ui.invalidate('ui.render')
  } catch (error) {
    // A card that fails stays as it was, and the work goes on.
    $.ui.log(`english-coach: ${String(error)}`, { to: 'debug' })
  } finally {
    isBusy = false
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const started = await next(e)
    void coach($, 'show')
    return started
  })

  // A new request brings a skipped card back: something to do while the assistant works.
  on('prompt.submit', ($, e, next) => {
    if (!e.isMeta) void coach($, 'show')
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, ($, e, next) => {
    if (card === null || isHidden || e.props.hasSurvey) return next(e)
    const { Box, Button, Input, Text } = $.ui.resolve(e)

    if (card.paused) {
      return (
        <Box columnGap={1}>
          <Text dimColor>{'Inglês pausado'}</Text>
          <Button key="resume" label="ligar" dimColor onPress={() => coach($, 'resume')} />
        </Box>
      )
    }
    const { lead, lines, ask, options, status } = card

    return (
      <Box flexDirection="column" rowGap={1} paddingY={1}>
        <Text dimColor>{status ? `Inglês de hoje · ${status}` : 'Inglês de hoje'}</Text>
        {lead === null ? null : <Text>{lead}</Text>}
        {lines.length === 0 ? null : <Text>{lines.join('\n')}</Text>}
        <Text bold>{ask}</Text>
        {options.length === 0 ? null : (
          <Box columnGap={1} rowGap={1} flexWrap="wrap">
            {options.map(option => (
              <Button key={`option-${option}`} label={option} onPress={() => coach($, 'answer', option)} />
            ))}
          </Box>
        )}
        <Box columnGap={1} rowGap={1} flexWrap="wrap">
          <Input
            key="answer"
            placeholder={options.length === 0 ? 'escreva em inglês' : 'ou escreva'}
            submitLabel="enviar"
            value=""
            onSubmit={value => coach($, 'answer', value)}
          />
          <Button key="skip" label="pular" dimColor onPress={() => coach($, 'skip')} />
          <Button
            key="menu"
            label="opções"
            dimColor
            onPress={() => {
              isMenuOpen = !isMenuOpen
              $.ui.invalidate('ui.render')
            }}
          />
        </Box>
        {isMenuOpen ? (
          <Box columnGap={1} rowGap={1} flexWrap="wrap">
            <Button key="easier" label="mais fácil" dimColor onPress={() => coach($, 'easier')} />
            <Button key="harder" label="mais difícil" dimColor onPress={() => coach($, 'harder')} />
            <Button key="pause" label="pausar inglês" dimColor onPress={() => coach($, 'pause')} />
          </Box>
        ) : null}
      </Box>
    )
  })
}
