import { describe, expect, it } from 'vitest'
import { fieldKind } from './preset-field'

describe('fieldKind', () => {
  it('reads a select whose choices carry labels (#354)', () => {
    const kind = fieldKind({
      anyOf: [{ type: 'string', enum: ['housenumber', 'street'] }, { type: 'null' }],
      'x-labels': { housenumber: 'Numéro de rue', street: 'Rue' },
    })
    expect(kind).toEqual({
      type: 'string',
      options: [
        { value: 'housenumber', label: 'Numéro de rue' },
        { value: 'street', label: 'Rue' },
      ],
    })
  })

  it('falls back to the value when a choice has no label', () => {
    expect(fieldKind({ type: 'string', enum: ['regions'] }).options).toEqual([
      { value: 'regions', label: 'regions' },
    ])
  })

  it('reads a plain field as having no choices', () => {
    expect(fieldKind({ type: 'integer' })).toEqual({ type: 'integer', options: [] })
  })
})
