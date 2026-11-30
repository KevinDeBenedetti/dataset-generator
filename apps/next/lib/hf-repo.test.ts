import { describe, expect, it } from 'vitest'
import { HF_REPO_PATTERN, defaultTargetRepo, slugify } from './hf-repo'

describe('target repo', () => {
  it('slugs a name into a valid Hub repo name', () => {
    expect(slugify('Portfolio Q&A — été')).toBe('portfolio-q-a-ete')
    expect(slugify('***')).toBe('dataset')
    expect(defaultTargetRepo('My docs', 'kevin')).toBe('kevin/my-docs')
    expect(defaultTargetRepo('My docs')).toBe('my-docs')
  })

  it('matches the server rule', () => {
    expect(HF_REPO_PATTERN.test('kevin/qa')).toBe(true)
    expect(HF_REPO_PATTERN.test('qa')).toBe(true)
    expect(HF_REPO_PATTERN.test('a/b/c')).toBe(false)
    expect(HF_REPO_PATTERN.test('not a repo')).toBe(false)
  })
})
