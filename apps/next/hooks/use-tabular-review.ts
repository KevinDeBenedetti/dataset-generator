import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  addRecipeStep,
  getDraftRows,
  getTabularDraft,
  reviewTabularDraft,
  type DraftRowsQuery,
} from '@/api/sdk'

export const tabularDraftKey = (runId: string) => ['runs', runId, 'draft']

export function useTabularDraft(runId: string) {
  return useQuery({ queryKey: tabularDraftKey(runId), queryFn: () => getTabularDraft(runId) })
}

export function useDraftRows(runId: string, query: DraftRowsQuery) {
  return useQuery({
    queryKey: [...tabularDraftKey(runId), 'rows', query],
    queryFn: () => getDraftRows(runId, query),
    placeholderData: keepPreviousData,
  })
}

export function useReviewDraft(runId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ decision, comment }: { decision: 'approved' | 'rejected'; comment?: string }) =>
      reviewTabularDraft(runId, decision, comment),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: tabularDraftKey(runId) }),
  })
}

// The review's suggested step, added to the recipe's current steps (#364).
export function useAddRecipeStep() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ recipeId, step }: { recipeId: string; step: Record<string, unknown> }) =>
      addRecipeStep(recipeId, step),
    // The list and the recipe itself: ['recipes'] prefixes both.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['recipes'] }),
  })
}
