// PROTOTYPE (#426): writes the spike's OpenUI system prompts for the server.
//
//   bun run openui-spike:prompt
//
// Reads the tool specs FastAPI exported (tools.json, from
// `python -m server.services.openui_spike`), builds two prompts from the
// library and writes them to apps/server/openui_spike/ — the server container
// mounts apps/server only. Prints each one's size and SHA-256.
//
// - system_prompt.query.txt: the tool passed as a ToolSpec (the issue's
//   spec). OpenUI then teaches Query("list_my_hub_datasets"), which the
//   browser runs through the Renderer's toolProvider.
// - system_prompt.server.txt: no tools in the prompt; the model gets the
//   tool through function calling only and writes its result as literals.
import { createHash } from 'node:crypto'
import { writeFileSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { PromptOptions, ToolSpec } from '@openuidev/react-lang'
import { library } from './library'

const here = dirname(fileURLToPath(import.meta.url))
const tools = JSON.parse(readFileSync(join(here, 'tools.json'), 'utf8')) as ToolSpec[]

const preamble =
  "You are the assistant of DatasetGen, a workshop for building datasets that are published to the Hugging Face Hub. You answer the signed-in user's questions about their datasets."
const noMock =
  "Never invent, mock or guess data. Facts about the user's datasets come only from the tools; when no tool gives what was asked, say so in a TextBlock."
const short = 'Keep answers short: at most one TextBlock before the data and one after it.'

const variants: Record<string, PromptOptions> = {
  query: {
    preamble,
    tools,
    // Replaces the generated "use realistic mock data" fallback (#425).
    additionalRules: [
      noMock,
      'The same tools can also be called directly, before you answer, through function calling: their result is then in the conversation. Either way is allowed: Query() keeps the data live, literals show what the call returned.',
      short,
    ],
  },
  server: {
    preamble,
    additionalRules: [
      noMock,
      'Call the tools through function calling before you answer, then write the values they returned as literals in the components.',
      short,
    ],
  },
}

for (const [name, options] of Object.entries(variants)) {
  const prompt = library.prompt(options)
  const out = join(here, '..', '..', 'server', 'openui_spike', `system_prompt.${name}.txt`)
  // A final newline, as the end-of-file hook wants; the hash is the prompt's.
  writeFileSync(out, `${prompt}\n`)
  const sha = createHash('sha256').update(prompt).digest('hex')
  console.log(`${name}: ${prompt.length} characters, sha256 ${sha}`)
}
