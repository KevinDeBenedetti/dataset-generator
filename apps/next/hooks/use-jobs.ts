import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  cancelJobRun,
  type DraftSelection,
  getDraftChecks,
  getDrafts,
  getJobRun,
  publishJobRun,
} from '@/api/sdk'
import type { JobRunOut } from '@/api/types'
import { ACTIVE_RUN, runEnded } from './run-state'
import { HUB_QUERY_KEY } from './use-hub'

export const DRAFTS_QUERY_KEY = ['drafts']

/** A draft's near-duplicates and rule failures (computed by the server). */
export function useDraftChecks(runId: string, enabled: boolean) {
  return useQuery({
    queryKey: ['draft-checks', runId],
    queryFn: () => getDraftChecks(runId),
    enabled,
    staleTime: Infinity,
  })
}

/** Your drafts waiting for a review (file, web page and recipe runs). */
export function useDrafts() {
  return useQuery({ queryKey: DRAFTS_QUERY_KEY, queryFn: getDrafts })
}
export const JOB_RUN_QUERY_KEY = 'job-run'

// One run's state, polled every 2 s while it is queued or running. When it
// ends, what it made shows up elsewhere: the drafts (the sidebar's badge
// included), a dataset it published.
export function useJobRun(runId: string | null | undefined) {
  const queryClient = useQueryClient()
  return useQuery({
    queryKey: [JOB_RUN_QUERY_KEY, runId],
    queryFn: async () => {
      const previous = queryClient.getQueryData<JobRunOut>([JOB_RUN_QUERY_KEY, runId])
      const run = await getJobRun(runId as string)
      if (runEnded(previous?.status, run.status)) {
        void queryClient.invalidateQueries({ queryKey: DRAFTS_QUERY_KEY })
        void queryClient.invalidateQueries({ queryKey: [HUB_QUERY_KEY] })
      }
      return run
    },
    enabled: !!runId,
    refetchInterval: (query) => (ACTIVE_RUN.has(query.state.data?.status ?? '') ? 2000 : false),
  })
}

export function usePublishJobRun(runId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (selection: DraftSelection) => publishJobRun(runId, selection),
    onSuccess: (run: JobRunOut) => {
      queryClient.setQueryData([JOB_RUN_QUERY_KEY, run.id], run)
      queryClient.invalidateQueries({ queryKey: DRAFTS_QUERY_KEY })
      // The dataset changed on the Hub.
      queryClient.invalidateQueries({ queryKey: ['hub'] })
    },
  })
}

export function useCancelJobRun(runId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => cancelJobRun(runId),
    onSuccess: (run: JobRunOut) => {
      queryClient.setQueryData([JOB_RUN_QUERY_KEY, run.id], run)
    },
  })
}
