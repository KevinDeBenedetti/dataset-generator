import { createTranslator, IntlErrorCode } from 'next-intl'
import { describe, expect, it } from 'vitest'
import en from './en.json'
import fr from './fr.json'

type Tree = { [key: string]: string | Tree }

function leaves(tree: Tree, prefix = ''): Record<string, string> {
  const all: Record<string, string> = {}
  for (const [key, value] of Object.entries(tree)) {
    const path = prefix ? `${prefix}.${key}` : key
    if (typeof value === 'string') all[path] = value
    else Object.assign(all, leaves(value, path))
  }
  return all
}

const placeholders = (text: string) => (text.match(/\{[a-zA-Z]+/g) ?? []).toSorted()

describe('messages', () => {
  const english = leaves(en)
  const french = leaves(fr)

  it('has the same keys in English and French', () => {
    expect(Object.keys(french).toSorted()).toEqual(Object.keys(english).toSorted())
  })

  it('has no empty message', () => {
    for (const [key, text] of [...Object.entries(english), ...Object.entries(french)]) {
      expect(text.trim(), key).not.toBe('')
    }
  })

  // next-intl reads every message as ICU: a literal brace must be quoted
  // ('{…}'), or the message fails at render time with MALFORMED_ARGUMENT.
  it('parses every message as ICU', () => {
    for (const [locale, messages, keys] of [
      ['en', en, english],
      ['fr', fr, french],
    ] as const) {
      const malformed: string[] = []
      const t = createTranslator({
        locale,
        messages,
        onError: (error) => {
          if (error.code === IntlErrorCode.INVALID_MESSAGE) malformed.push(error.message)
        },
      })
      for (const key of Object.keys(keys)) (t as (key: string) => string)(key)
      expect(malformed, locale).toEqual([])
    }
  })

  it('uses the same placeholders in both languages', () => {
    for (const [key, text] of Object.entries(english)) {
      expect(placeholders(french[key] ?? ''), key).toEqual(placeholders(text))
    }
  })
})
