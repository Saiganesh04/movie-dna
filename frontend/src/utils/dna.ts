// DNA dimension definitions
export const DNA_DIMENSIONS = [
  'pacing',
  'emotional_depth',
  'visual_style',
  'dialogue_density',
  'complexity',
  'tension',
  'humor',
  'action_intensity',
  'originality',
  'rewatchability',
  'soundtrack',
  'depth',
] as const

export type DNADimensionKey = (typeof DNA_DIMENSIONS)[number]

// DNA dimension info
export const DNA_DIMENSION_INFO: Record<
  DNADimensionKey,
  { label: string; description: string; lowLabel: string; highLabel: string }
> = {
  pacing: {
    label: 'Pacing',
    description: 'How fast the movie moves',
    lowLabel: 'Slow burn',
    highLabel: 'Rapid fire',
  },
  emotional_depth: {
    label: 'Emotional Depth',
    description: 'How deeply it hits emotionally',
    lowLabel: 'Light touch',
    highLabel: 'Gut-wrenching',
  },
  visual_style: {
    label: 'Visual Style',
    description: 'Cinematography & visual quality',
    lowLabel: 'Functional',
    highLabel: 'Stunning',
  },
  dialogue_density: {
    label: 'Dialogue',
    description: 'How dialogue-driven the film is',
    lowLabel: 'Visual storytelling',
    highLabel: 'Talk-heavy',
  },
  complexity: {
    label: 'Complexity',
    description: 'Plot intricacy & layers',
    lowLabel: 'Straightforward',
    highLabel: 'Mind-bending',
  },
  tension: {
    label: 'Tension',
    description: 'Suspense & stress level',
    lowLabel: 'Relaxed',
    highLabel: 'Edge of seat',
  },
  humor: {
    label: 'Humor',
    description: 'Comedy content',
    lowLabel: 'Serious',
    highLabel: 'Hilarious',
  },
  action_intensity: {
    label: 'Action',
    description: 'Physical action & spectacle',
    lowLabel: 'Quiet',
    highLabel: 'Non-stop',
  },
  originality: {
    label: 'Originality',
    description: 'How unique/fresh it feels',
    lowLabel: 'Familiar',
    highLabel: 'Groundbreaking',
  },
  rewatchability: {
    label: 'Rewatchability',
    description: 'How well it holds up on rewatch',
    lowLabel: 'One-time',
    highLabel: 'Endlessly rewatchable',
  },
  soundtrack: {
    label: 'Soundtrack',
    description: 'Music quality/importance',
    lowLabel: 'Background',
    highLabel: 'Iconic',
  },
  depth: {
    label: 'Thematic Depth',
    description: 'Philosophical/thematic weight',
    lowLabel: 'Entertainment',
    highLabel: 'Profound',
  },
}

// Convert DNA object to array of values in order
export function dnaToVector(dna: Record<string, number>): number[] {
  return DNA_DIMENSIONS.map((dim) => dna[dim] || 50)
}

// Get top N dimensions from DNA
export function getTopDimensions(
  dna: Record<string, number>,
  n = 3
): Array<{ dimension: DNADimensionKey; value: number }> {
  return DNA_DIMENSIONS.map((dim) => ({ dimension: dim, value: dna[dim] || 0 }))
    .sort((a, b) => b.value - a.value)
    .slice(0, n)
}

// Get lowest N dimensions from DNA
export function getLowestDimensions(
  dna: Record<string, number>,
  n = 3
): Array<{ dimension: DNADimensionKey; value: number }> {
  return DNA_DIMENSIONS.map((dim) => ({ dimension: dim, value: dna[dim] || 0 }))
    .sort((a, b) => a.value - b.value)
    .slice(0, n)
}

// Calculate cosine similarity between two DNA profiles
export function cosineSimilarity(
  dnaA: Record<string, number>,
  dnaB: Record<string, number>
): number {
  const vecA = dnaToVector(dnaA)
  const vecB = dnaToVector(dnaB)

  let dotProduct = 0
  let normA = 0
  let normB = 0

  for (let i = 0; i < vecA.length; i++) {
    dotProduct += vecA[i] * vecB[i]
    normA += vecA[i] * vecA[i]
    normB += vecB[i] * vecB[i]
  }

  normA = Math.sqrt(normA)
  normB = Math.sqrt(normB)

  if (normA === 0 || normB === 0) return 0
  return dotProduct / (normA * normB)
}

// Blend two DNA profiles (midpoint)
export function blendDNA(
  dnaA: Record<string, number>,
  dnaB: Record<string, number>
): Record<string, number> {
  const blended: Record<string, number> = {}
  for (const dim of DNA_DIMENSIONS) {
    blended[dim] = ((dnaA[dim] || 50) + (dnaB[dim] || 50)) / 2
  }
  return blended
}
