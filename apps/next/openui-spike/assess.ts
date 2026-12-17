// PROTOTYPE (#426): is one streamed answer a valid OpenUI program?
import { createParser } from '@openuidev/react-lang'
import { library } from './library'

const parser = createParser(library.toJSONSchema(), 'Answer')

// Models often wrap code in a Markdown fence despite the prompt.
const FENCE = /^\s*```[\w-]*\s*\n([\s\S]*?)\n?```\s*$/

export interface Assessment {
  valid: boolean
  fenced: boolean
  root: boolean
  incomplete: boolean
  unresolved: string[]
  orphaned: string[]
  errors: string[]
  queries: string[]
  statements: number
}

/** The program to render: the answer without a surrounding code fence. */
export function programOf(text: string): { code: string; fenced: boolean } {
  const m = FENCE.exec(text)
  return m ? { code: m[1], fenced: true } : { code: text, fenced: false }
}

export function assess(text: string): Assessment {
  const { code, fenced } = programOf(text)
  const r = parser.parse(code)
  const errors = r.meta.errors.map((e) => `${e.component ?? '?'}${e.path ?? ''}: ${e.message}`)
  const queries = r.queryStatements.map((q) => q.statementId)
  return {
    valid:
      r.root !== null &&
      !r.meta.incomplete &&
      r.meta.errors.length === 0 &&
      r.meta.unresolved.length === 0 &&
      r.meta.orphaned.length === 0,
    fenced,
    root: r.root !== null,
    incomplete: r.meta.incomplete,
    unresolved: r.meta.unresolved,
    orphaned: r.meta.orphaned,
    errors,
    queries,
    statements: r.meta.statementCount,
  }
}
