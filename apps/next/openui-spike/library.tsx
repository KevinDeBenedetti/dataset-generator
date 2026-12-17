// PROTOTYPE (#426, branch spike/openui, never merged): the OpenUI library of
// the spike — a text block, a table of rows and a dataset card, under one
// root that stacks them. Imported by the prompt script (bun) and the page.
import { createLibrary, defineComponent } from '@openuidev/react-lang'
import { z } from 'zod'

const cell = z.union([z.string(), z.number(), z.boolean(), z.null()])

export const TextBlock = defineComponent({
  name: 'TextBlock',
  description: 'A paragraph of plain text. Use for explanations and short answers.',
  props: z.object({
    text: z.string().describe('The paragraph, plain text'),
  }),
  component: ({ props }) => <p className="text-sm leading-6 whitespace-pre-wrap">{props.text}</p>,
})

export const RowsTable = defineComponent({
  name: 'RowsTable',
  description: 'A table of rows under named columns. Each row has one cell per column.',
  props: z.object({
    columns: z.array(z.string()).describe('Column headers, in order'),
    rows: z.array(z.array(cell)).describe('Rows, each an array of cells in column order'),
    caption: z.string().optional().describe('A short caption above the table'),
  }),
  component: ({ props }) => (
    <div className="overflow-x-auto rounded-md border">
      {props.caption ? (
        <div className="border-b px-3 py-2 text-xs text-muted-foreground">{props.caption}</div>
      ) : null}
      <table className="w-full text-sm">
        <thead>
          <tr>
            {props.columns.map((c, i) => (
              <th key={i} className="px-3 py-2 text-left font-medium">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {props.rows.map((row, r) => (
            <tr key={r} className="border-t">
              {row.map((v, i) => (
                <td key={i} className="px-3 py-1.5">
                  {v === null ? '—' : String(v)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  ),
})

export const DatasetCard = defineComponent({
  name: 'DatasetCard',
  description: 'One Hugging Face Hub dataset: its id, link, visibility and a few numbers.',
  props: z.object({
    id: z.string().describe('The repo id, owner/name'),
    url: z.string().optional().describe('Its Hub page'),
    description: z.string().optional(),
    private: z.boolean().optional(),
    downloads: z.number().optional(),
    likes: z.number().optional(),
    tags: z.array(z.string()).optional(),
    lastModified: z.string().optional().describe('ISO date of the last change'),
  }),
  component: ({ props }) => (
    <div className="rounded-md border p-3 text-sm">
      <div className="flex items-center gap-2">
        {props.url ? (
          <a href={props.url} target="_blank" rel="noreferrer" className="font-medium underline">
            {props.id}
          </a>
        ) : (
          <span className="font-medium">{props.id}</span>
        )}
        {props.private ? <span className="rounded border px-1 text-xs">private</span> : null}
      </div>
      {props.description ? <p className="mt-1 text-muted-foreground">{props.description}</p> : null}
      <div className="mt-1 text-xs text-muted-foreground">
        {[
          props.downloads != null ? `${props.downloads} downloads` : null,
          props.likes != null ? `${props.likes} likes` : null,
          props.lastModified ? `updated ${props.lastModified}` : null,
          props.tags?.length ? props.tags.slice(0, 5).join(', ') : null,
        ]
          .filter(Boolean)
          .join(' · ')}
      </div>
    </div>
  ),
})

export const Answer = defineComponent({
  name: 'Answer',
  description: 'The root of every answer: its blocks, top to bottom.',
  props: z.object({
    children: z.array(z.union([TextBlock.ref, RowsTable.ref, DatasetCard.ref])),
  }),
  component: ({ props, renderNode }) => (
    <div className="flex flex-col gap-3">{renderNode(props.children)}</div>
  ),
})

export const library = createLibrary({
  components: [Answer, TextBlock, RowsTable, DatasetCard],
  root: 'Answer',
})
