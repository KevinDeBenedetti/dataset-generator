import type { PresetField } from '../../api/sdk'

export interface FieldKind {
  type: string
  // A select's choices: the value sent, and the label shown (#354).
  options: { value: string; label: string }[]
}

// A preset form field's kind, from its JSON Schema (an optional one is
// anyOf [x, null]). The server labels each choice in the user's language.
export function fieldKind(field: PresetField): FieldKind {
  const own = field.anyOf?.find((f) => f.type !== 'null') ?? field
  const labels = field['x-labels'] ?? {}
  return {
    type: own.type ?? 'string',
    options: (own.enum ?? []).map((value) => ({ value, label: labels[value] ?? value })),
  }
}
