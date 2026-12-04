import { describe, expect, it } from 'vitest'

import { uploadAccept } from './upload-accept'

describe('uploadAccept', () => {
  it('leaves SQL dumps out while their connector is off', () => {
    expect(uploadAccept(['upload', 'datagouv', 'rest'])).toBe(
      '.csv,.tsv,.txt,.json,.jsonl,.ndjson,.parquet,.xlsx',
    )
  })

  it('offers .sql and .gz once the server lists the SQL dump connector', () => {
    expect(uploadAccept(['upload', 'sql_dump'])).toBe(
      '.csv,.tsv,.txt,.json,.jsonl,.ndjson,.parquet,.xlsx,.sql,.gz',
    )
  })
})
