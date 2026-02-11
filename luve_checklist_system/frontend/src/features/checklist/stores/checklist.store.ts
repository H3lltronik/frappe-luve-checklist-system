import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  RequirementFilterStatus,
  RequirementSortField,
  RequirementStatus,
  SortOrder,
  type UserInfo,
  type CompanyInfo,
  type ChecklistRequirement,
  type RequirementsFilterState,
} from '../types'
import { searchRequirements } from '../utils/search'
import defaultState from './dev-state.json'

/** In-memory pending files per requirement (not persisted). */
export type PendingUploadsState = Record<string, File[]>

const initialState = defaultState.checklist as {
  accessToken: string | null
  userInfo: UserInfo
  companyInfo: CompanyInfo
  requirements: ChecklistRequirement[]
  selectedRequirementId: string | null
  requirementsFilter: RequirementsFilterState
}

export const useChecklistStore = defineStore('checklist', () => {
  const accessToken = ref<string | null>(structuredClone(initialState.accessToken))
  const userInfo = ref<UserInfo>(structuredClone(initialState.userInfo))
  const companyInfo = ref<CompanyInfo>(structuredClone(initialState.companyInfo))
  const requirements = ref<ChecklistRequirement[]>(structuredClone(initialState.requirements))
  const selectedRequirementId = ref<string | null>(structuredClone(initialState.selectedRequirementId))
  const requirementsFilter = ref<RequirementsFilterState>(structuredClone(initialState.requirementsFilter))
  const pendingUploads = ref<PendingUploadsState>({})
  const sendingFiles = ref(false)
  const uploadProgress = ref(0)

  const selectedRequirement = computed((): ChecklistRequirement | null => {
    const id = selectedRequirementId.value
    if (id == null) return null
    return requirements.value.find((r) => r.id === id) ?? null
  })

  const filteredRequirements = computed((): ChecklistRequirement[] => {
    const { filterStatus, sortField, sortOrder, searchQuery } = requirementsFilter.value
    let list = requirements.value

    if (searchQuery.trim().length > 0) {
      list = searchRequirements(list, searchQuery)
    }

    if (filterStatus !== RequirementFilterStatus.ALL) {
      list = list.filter((r) => r.status === filterStatus)
    }
    const order = sortOrder === SortOrder.ASC ? 1 : -1
    return [...list].sort((a, b) => {
      if (sortField === RequirementSortField.NAME) return order * a.name.localeCompare(b.name)
      if (sortField === RequirementSortField.STATUS)
        return order * (a.status === b.status ? 0 : a.status === RequirementStatus.READY ? 1 : -1)
      if (sortField === RequirementSortField.FILES) return order * (a.maxFiles - b.maxFiles)
      return 0
    })
  })

  const completedCount = computed(() =>
    requirements.value.filter((r) => r.status === RequirementStatus.READY).length
  )
  const totalCount = computed(() => requirements.value.length)

  function setAccessToken(token: string | null): void {
    accessToken.value = token
  }

  function setUserInfo(partial: Partial<UserInfo>): void {
    userInfo.value = { ...userInfo.value, ...partial }
  }

  function setCompanyInfo(partial: Partial<CompanyInfo>): void {
    companyInfo.value = { ...companyInfo.value, ...partial }
  }

  function setFilterStatus(status: RequirementFilterStatus): void {
    requirementsFilter.value = { ...requirementsFilter.value, filterStatus: status }
  }

  function setSort(field: RequirementSortField, order: SortOrder): void {
    requirementsFilter.value = { ...requirementsFilter.value, sortField: field, sortOrder: order }
  }

  function setSearchQuery(query: string): void {
    requirementsFilter.value = { ...requirementsFilter.value, searchQuery: query }
  }

  function setRequirements(reqs: ChecklistRequirement[]): void {
    requirements.value = reqs
  }

  function setRequirementStatus(id: string, status: RequirementStatus): void {
    const r = requirements.value.find((x) => x.id === id)
    if (r) r.status = status
  }

  function setSelectedRequirementId(id: string | null): void {
    if (id === null || requirements.value.some((r) => r.id === id)) {
      selectedRequirementId.value = id
    }
  }

  function getPendingFiles(requirementId: string): File[] {
    return pendingUploads.value[requirementId] ?? []
  }

  function addFilesToRequirement(requirementId: string, newFiles: File[]): void {
    const current = pendingUploads.value[requirementId] ?? []
    pendingUploads.value = {
      ...pendingUploads.value,
      [requirementId]: [...current, ...newFiles],
    }
  }

  function removeFileFromRequirement(requirementId: string, fileIndex: number): void {
    const current = pendingUploads.value[requirementId] ?? []
    if (fileIndex < 0 || fileIndex >= current.length) return
    const next = current.filter((_, i) => i !== fileIndex)
    const nextState = { ...pendingUploads.value }
    if (next.length === 0) delete nextState[requirementId]
    else nextState[requirementId] = next
    pendingUploads.value = nextState
  }

  function clearPendingUploads(): void {
    pendingUploads.value = {}
  }

  function setSendingFiles(value: boolean): void {
    sendingFiles.value = value
  }

  function setUploadProgress(value: number): void {
    uploadProgress.value = Math.min(100, Math.max(0, value))
  }

  return {
    accessToken,
    userInfo,
    companyInfo,
    requirements,
    selectedRequirementId,
    selectedRequirement,
    filteredRequirements,
    completedCount,
    totalCount,
    requirementsFilter,
    setAccessToken,
    setUserInfo,
    setCompanyInfo,
    setRequirements,
    setRequirementStatus,
    setSelectedRequirementId,
    setFilterStatus,
    setSort,
    setSearchQuery,
    pendingUploads,
    getPendingFiles,
    addFilesToRequirement,
    removeFileFromRequirement,
    clearPendingUploads,
    sendingFiles,
    uploadProgress,
    setSendingFiles,
    setUploadProgress,
  }
})
