// A Hugging Face dataset repo id, as the server checks it (schemas/recipes.py),
// and the default one a new dataset publishes to.

export const HF_REPO_PATTERN =
  /^(?:[A-Za-z0-9][A-Za-z0-9._-]{0,95}\/)?[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/

/** A valid Hugging Face repo name from free text. */
export function slugify(name: string): string {
  const slug = name
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^A-Za-z0-9._-]+/g, '-')
    .replace(/^[-._]+|[-._]+$/g, '')
    .toLowerCase()
    .slice(0, 96)
  return slug || 'dataset'
}

/** Where a new dataset publishes by default: `<namespace>/<slug>`. */
export function defaultTargetRepo(name: string, namespace?: string | null): string {
  const slug = slugify(name)
  return namespace ? `${namespace}/${slug}` : slug
}
