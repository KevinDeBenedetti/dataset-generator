// The file types the upload picker offers: a SQL dump (.sql, .sql.gz) only when
// the server lists its connector, else it would answer 422 (#372).
const FILES = '.csv,.tsv,.txt,.json,.jsonl,.ndjson,.parquet,.xlsx'

export function uploadAccept(kinds: readonly string[]): string {
  return kinds.includes('sql_dump') ? `${FILES},.sql,.gz` : FILES
}
