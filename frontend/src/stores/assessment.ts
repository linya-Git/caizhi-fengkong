import { ref } from 'vue'

interface AssessData {
  ageRange: string
  monthlyIncome: string
  monthlyDebt: string
  riskPreference: string
  investmentExperience: string
  financialGoal: string
}

const current = ref<AssessData | null>(null)
const totalScore = ref(0)
const riskLevel = ref('')

export function useAssessment() {
  function save(data: AssessData, score: number, level: string) {
    current.value = data
    totalScore.value = score
    riskLevel.value = level
  }

  return { current, totalScore, riskLevel, save }
}
