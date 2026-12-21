'use client'

// PROTOTYPE (#426, branch spike/openui, never merged): stream one OpenUI
// answer from FastAPI (POST /openui-spike/stream) and render it. "Run all"
// sends the 20 prompts of openui-spike/prompts.json one after the other and
// writes a Markdown table of the results, to paste into the issue.
import '@/openui-spike/devtools-off'
import { useRef, useState } from 'react'
import { Renderer, type OpenUIError } from '@openuidev/react-lang'
import { API_BASE_URL } from '@/api/sdk'
import { fetchWithRefresh } from '@/api/refresh'
import { library } from '@/openui-spike/library'
import { assess, programOf, type Assessment } from '@/openui-spike/assess'
import PROMPTS from '@/openui-spike/prompts.json'

type Variant = 'query' | 'server'

interface ToolEvent {
  name: string
  arguments: string
  result_chars: number
  error: boolean
  // The server's guard answered it from the conversation: a repeated call.
  repeat?: boolean
  // A call to a tool that does not exist, such as a component's name.
  unknown?: boolean
}

interface Run {
  prompt: string
  // As the server reported it (done, or the cap's error), else as sent: a
  // reload can leave the select showing another variant than the state.
  variant: string
  text: string
  tools: ToolEvent[]
  // The server asked for the answer in a request without tools: after a
  // repeated or unknown call, or at the last round.
  forced?: boolean
  usage: Record<string, number>
  model: string
  promptChars: number | null
  error: string | null
  ms: number
  assessment: Assessment | null
  // Round of the text kept: only the last round's text is the program.
  round: number
  // Round 1's prompt tokens: the system prompt plus the user's prompt.
  firstPromptTokens: number | null
  // The Renderer's onError (errors, not warnings), read once Query() settled.
  renderErrors: string[]
  valid: boolean
  // Query() calls the browser made through the toolProvider, and their rows.
  browserCalls: number
  browserRows: number | null
}

// Query("list_my_hub_datasets") in a program runs here, in the browser, on
// the read endpoint the Hub page already uses (#425's hybrid). The calls are
// counted, so a run waits for them before it reads the Renderer's errors.
const browserTool = { inFlight: 0, calls: 0, rows: null as number | null }

const toolProvider = {
  list_my_hub_datasets: async (args: Record<string, unknown>) => {
    browserTool.inFlight += 1
    browserTool.calls += 1
    try {
      const qs = typeof args.author === 'string' ? `?author=${encodeURIComponent(args.author)}` : ''
      const res = await fetchWithRefresh(`${API_BASE_URL}/hub/datasets${qs}`, {}, API_BASE_URL)
      if (!res.ok) throw new Error(`GET /hub/datasets: ${res.status}`)
      const body = await res.json()
      browserTool.rows = Array.isArray(body?.datasets) ? body.datasets.length : null
      return body
    } finally {
      browserTool.inFlight -= 1
    }
  },
}

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

/** Waits until no browser tool call is running (30 s at most), then a tick
 *  for the Renderer to report the errors of what it rendered. */
async function settle() {
  await sleep(300)
  for (let waited = 0; browserTool.inFlight > 0 && waited < 30_000; waited += 200) {
    await sleep(200)
  }
  await sleep(500)
}

async function streamOne(
  prompt: string,
  variant: Variant,
  onText: (text: string) => void,
): Promise<Run> {
  const started = performance.now()
  const run: Run = {
    prompt,
    variant,
    text: '',
    tools: [],
    usage: {},
    model: '',
    promptChars: null,
    error: null,
    ms: 0,
    assessment: null,
    round: 0,
    firstPromptTokens: null,
    renderErrors: [],
    valid: false,
    browserCalls: 0,
    browserRows: null,
  }
  try {
    const res = await fetchWithRefresh(
      `${API_BASE_URL}/openui-spike/stream`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, variant }),
      },
      API_BASE_URL,
    )
    if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}: ${await res.text()}`)
    const reader = res.body.pipeThrough(new TextDecoderStream()).getReader()
    let buffer = ''
    for (;;) {
      const { value, done } = await reader.read()
      if (done) break
      buffer += value
      let cut: number
      while ((cut = buffer.indexOf('\n\n')) >= 0) {
        const frame = buffer.slice(0, cut)
        buffer = buffer.slice(cut + 2)
        if (!frame.startsWith('data: ')) continue
        const event = JSON.parse(frame.slice(6))
        if (event.type === 'text') {
          // Text before a tool call is not part of the program.
          if (event.round !== run.round) {
            run.round = event.round
            run.text = ''
          }
          run.text += event.delta
          onText(run.text)
        } else if (event.type === 'tool') {
          run.tools.push(event)
        } else if (event.type === 'done' || event.type === 'error') {
          if (event.type === 'error') run.error = event.message
          // A last round that wrote nothing has no program: an earlier
          // round's text is not one.
          if (event.type === 'done' && event.rounds !== run.round) {
            run.text = ''
            onText('')
          }
          // The answer's summary, on done and on an error raised once the
          // model was called.
          if (event.variant) run.variant = event.variant
          if (event.model) run.model = event.model
          if (event.system_prompt_chars) run.promptChars = event.system_prompt_chars
          if (event.totals) run.usage = event.totals
          if (event.first_prompt_tokens) run.firstPromptTokens = event.first_prompt_tokens
          if (event.answer_forced) run.forced = true
        }
      }
    }
  } catch (e) {
    run.error = e instanceof Error ? e.message : String(e)
  }
  run.ms = Math.round(performance.now() - started)
  run.assessment = run.text ? assess(run.text) : null
  return run
}

const cell = (s: string) => s.replace(/\|/g, '\\|').replace(/\n/g, ' ')

function path(run: Run): string {
  const server = run.tools.some((t) => !t.unknown)
  const query = (run.assessment?.queries.length ?? 0) > 0
  const p = server && query ? 'both' : server ? 'server tool' : query ? 'Query()' : 'none'
  return query ? `${p} (browser calls ${run.browserCalls}, rows ${run.browserRows ?? '?'})` : p
}

function verdict(run: Run): string {
  const a = run.assessment
  if (run.error) return `stream error: ${run.error}`
  if (!a) return 'empty'
  if (run.valid) return a.fenced ? 'valid (fenced)' : 'valid'
  if (!a.root) return 'no program'
  if (a.incomplete) return 'truncated'
  return [
    ...a.errors,
    ...a.unresolved.map((u) => `unresolved ${u}`),
    ...a.orphaned.map((o) => `orphaned ${o}`),
    ...run.renderErrors.map((e) => `render: ${e}`),
  ].join('; ')
}

// Server tool calls, the repeated ones (answered by the guard) counted apart.
function calls(run: Run): string {
  const repeats = run.tools.filter((t) => t.repeat).length
  const unknown = run.tools.filter((t) => t.unknown).length
  const notes = [
    repeats ? `${repeats} repeated` : '',
    unknown ? `${unknown} to an unknown tool` : '',
    run.forced ? 'answered without tools' : '',
  ].filter(Boolean)
  return notes.length ? `${run.tools.length} (${notes.join(', ')})` : `${run.tools.length}`
}

// The results tables outlive a reload: kept in localStorage as they grow, one
// per variant.
const runsKey = (variant: string) => `openui-spike:runs:${variant}`

function savedRuns(key: string): Run[] {
  try {
    return JSON.parse(localStorage.getItem(key) ?? '[]') as Run[]
  } catch {
    return []
  }
}

function markdown(runs: Run[]): string {
  const valid = runs.filter((r) => r.valid).length
  const head = [
    `Variant ${[...new Set(runs.map((r) => `\`${r.variant}\``))].join(', ')}, model \`${runs.find((r) => r.model)?.model ?? '?'}\`, system prompt ${runs.find((r) => r.promptChars)?.promptChars ?? '?'} characters.`,
    `**Valid: ${valid}/${runs.length}** · ended with an error: ${runs.filter((r) => r.error).length} · server tool called: ${runs.filter((r) => r.tools.some((t) => !t.unknown)).length} · more than one call: ${runs.filter((r) => r.tools.length > 1).length} · answered without tools: ${runs.filter((r) => r.forced).length} · Query() in program: ${runs.filter((r) => r.assessment?.queries.length).length}`,
    '',
    '| # | Prompt | Verdict | Data path | Tool calls | Round-1 prompt tokens | Completion tokens (all rounds) | ms |',
    '|---|---|---|---|---|---|---|---|',
  ]
  const rows = runs.map(
    (r, i) =>
      `| ${i + 1} | ${cell(r.prompt)} | ${cell(verdict(r))} | ${path(r)} | ${calls(r)} | ${r.firstPromptTokens ?? '?'} | ${r.usage.completion_tokens ?? '?'} | ${r.ms} |`,
  )
  return [...head, ...rows].join('\n')
}

export default function OpenUISpikePage() {
  const [variant, setVariant] = useState<Variant>('query')
  const [prompt, setPrompt] = useState(PROMPTS[0])
  const [text, setText] = useState<string | null>(null)
  const [streaming, setStreaming] = useState(false)
  const [last, setLast] = useState<Run | null>(null)
  const [renderErrors, setRenderErrors] = useState<OpenUIError[]>([])
  const [runs, setRuns] = useState<Run[]>([])
  const [progress, setProgress] = useState('')
  // The whole send, settling included: the buttons stay disabled throughout.
  const [running, setRunning] = useState(false)
  const busy = useRef(false)

  const saveRuns = (r: Run[]) => {
    setRuns(r)
    localStorage.setItem(runsKey(variant), JSON.stringify(r))
  }
  const latestErrors = useRef<OpenUIError[]>([])

  const one = async (p: string) => {
    setText('')
    setRenderErrors([])
    latestErrors.current = []
    browserTool.calls = 0
    browserTool.rows = null
    setStreaming(true)
    const run = await streamOne(p, variant, setText)
    setStreaming(false)
    // Let the Renderer finish: a Query() fetches in the browser after the
    // stream ends, and its errors reach onError only then.
    await settle()
    run.browserCalls = browserTool.calls
    run.browserRows = browserTool.rows
    run.renderErrors = latestErrors.current
      .filter((e) => e.severity !== 'warning')
      .map((e) => `${e.component ?? e.toolName ?? '?'}: ${e.message}`)
    run.valid = !run.error && Boolean(run.assessment?.valid) && run.renderErrors.length === 0
    setLast(run)
    return run
  }

  const send = async () => {
    if (busy.current) return
    busy.current = true
    setRunning(true)
    try {
      await one(prompt)
    } finally {
      busy.current = false
      setRunning(false)
    }
  }

  const runAll = async () => {
    if (busy.current) return
    busy.current = true
    setRunning(true)
    const done: Run[] = []
    try {
      saveRuns([])
      for (const [i, p] of PROMPTS.entries()) {
        setProgress(`${i + 1}/${PROMPTS.length}`)
        setPrompt(p)
        done.push(await one(p))
        saveRuns([...done])
      }
    } finally {
      setProgress('')
      busy.current = false
      setRunning(false)
    }
  }

  return (
    <section className="mx-auto flex w-full max-w-5xl flex-col gap-4 py-6 sm:px-4">
      <header>
        <h1 className="text-2xl font-bold">OpenUI spike (#426)</h1>
        <p className="text-sm text-muted-foreground">
          Prototype: FastAPI streams the answer (LiteLLM, your default model, one server-side tool);
          this page parses and renders it.
        </p>
      </header>

      <div className="flex flex-wrap items-center gap-3 text-sm">
        <label className="flex items-center gap-2">
          Prompt variant
          <select
            className="rounded border px-2 py-1"
            autoComplete="off"
            value={variant}
            onChange={(e) => setVariant(e.target.value as Variant)}
          >
            <option value="query">query — tool as a ToolSpec (Query() allowed)</option>
            <option value="server">server — function calling only</option>
          </select>
        </label>
        <button
          className="rounded border px-3 py-1 disabled:opacity-40"
          onClick={send}
          disabled={running}
        >
          Send
        </button>
        <button
          className="rounded border px-3 py-1 disabled:opacity-40"
          onClick={runAll}
          disabled={running}
        >
          Run all {PROMPTS.length}
        </button>
        <button
          className="rounded border px-3 py-1 disabled:opacity-40"
          onClick={() => setRuns(savedRuns(runsKey(variant)))}
          disabled={running}
        >
          Load saved results
        </button>
        {progress ? <span>{progress}</span> : null}
      </div>

      <textarea
        className="min-h-20 rounded border p-2 text-sm"
        autoComplete="off"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
      />

      <div className="rounded-md border p-4">
        <Renderer
          response={text ? programOf(text).code : null}
          library={library}
          isStreaming={streaming}
          toolProvider={toolProvider}
          onError={(errors) => {
            setRenderErrors(errors)
            latestErrors.current = errors
            if (errors.length) console.warn('[openui-spike] onError', errors)
          }}
        />
      </div>

      {last ? (
        <pre className="overflow-x-auto rounded bg-muted p-3 text-xs">
          {JSON.stringify(
            {
              variant: last.variant,
              verdict: verdict(last),
              path: path(last),
              tools: last.tools,
              forced: last.forced ?? false,
              usage: last.usage,
              model: last.model,
              promptChars: last.promptChars,
              firstPromptTokens: last.firstPromptTokens,
              valid: last.valid,
              ms: last.ms,
              assessment: last.assessment,
              onError: renderErrors,
            },
            null,
            2,
          )}
        </pre>
      ) : null}

      {last ? (
        <details>
          <summary className="cursor-pointer text-sm">Raw answer</summary>
          <pre className="overflow-x-auto rounded bg-muted p-3 text-xs whitespace-pre-wrap">
            {last.text}
          </pre>
        </details>
      ) : null}

      {runs.length ? (
        <label className="flex flex-col gap-1 text-sm">
          Results (Markdown, paste into #426)
          <textarea
            readOnly
            className="min-h-64 rounded border p-2 font-mono text-xs"
            value={markdown(runs)}
          />
        </label>
      ) : null}
    </section>
  )
}
