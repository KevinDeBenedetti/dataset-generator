// `addRecipeStep` (#364): the review's "Add mask" appends the suggested step to
// the recipe's steps as they are now, not to the steps saved with the run.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const A = { op: 'select', columns: ['id', 'email'] }
const B = { op: 'limit', rows: 10 }
const MASK = { op: 'mask', column: 'email', method: 'hash' }

function serve(steps: Record<string, unknown>[]) {
  const patched: unknown[] = []
  const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
    const request = input instanceof Request ? input : new Request(input)
    if (request.method === 'GET') {
      return Response.json({ id: 'rec', name: 'R', steps })
    }
    const body = await request.json()
    patched.push(body)
    return Response.json({ id: 'rec', name: 'R', ...body })
  })
  vi.stubGlobal('fetch', fetchMock)
  return patched
}

describe('addRecipeStep', () => {
  beforeEach(() => vi.resetModules())
  afterEach(() => vi.unstubAllGlobals())

  it('appends to the recipe as it is now', async () => {
    // The run's draft had [A]; the recipe was edited to [A, B] since.
    const patched = serve([A, B])
    const { addRecipeStep } = await import('./sdk')
    const saved = await addRecipeStep('rec', MASK)
    expect(patched).toEqual([{ steps: [A, B, MASK] }])
    expect(saved.steps).toEqual([A, B, MASK])
  })

  it('adds an equal step only once', async () => {
    const patched = serve([A, { ...MASK }])
    const { addRecipeStep } = await import('./sdk')
    const saved = await addRecipeStep('rec', MASK)
    expect(patched).toEqual([])
    expect(saved.steps).toEqual([A, MASK])
  })

  it('knows an equal step whose keys the server stored in another order', async () => {
    // Postgres JSONB keeps its own key order.
    const patched = serve([A, { method: 'hash', column: 'email', op: 'mask' }])
    const { addRecipeStep } = await import('./sdk')
    await addRecipeStep('rec', MASK)
    expect(patched).toEqual([])
  })
})
