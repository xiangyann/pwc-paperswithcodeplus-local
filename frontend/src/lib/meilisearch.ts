import { MeiliSearch } from 'meilisearch'

// MeiliSearch client configuration using Next.js API proxy
// This avoids CORS issues by proxying through our backend
export const meilisearchClient = new MeiliSearch({
  host: 'http://localhost:3000/api/meilisearch',
  apiKey: '' // Not needed since proxy handles auth
})

// Index names matching our backend
export const INDEXES = {
  PAPERS: 'pwc_papers',
  CLASSIFICATIONS: 'pwc_classifications', 
  EXTRACTIONS: 'pwc_tesseract_extractions',
  EXTERNAL_SOTA: 'pwc_external_sota'
}

// Paper interface matching our database schema
export interface Paper {
  meili_id: string
  arxiv_id: string
  title: string
  abstract: string
  authors: string
  primary_category: string
  categories: string
  published_date: string
  updated_date: string
}

// Classification interface
export interface Classification {
  meili_id: string
  arxiv_id: string
  title: string
  category: string
  classification_type: string
  confidence_score?: number
  classified_date: string
}

// SOTA extraction interface
export interface SOTAExtraction {
  meili_id: string
  arxiv_id: string
  title: string
  category: string
  extracted_sota: {
    datasets?: string[]
    metrics?: Array<{
      dataset: string
      metric: string
      value: string
    }>
    models?: string[]
    tables_found?: number
    figures_found?: number
  }
  extraction_status: string
  processing_time?: number
}

// External SOTA interface
export interface ExternalSOTA {
  meili_id: string
  source: string
  task_name: string
  dataset_name: string
  model_name: string
  metric_name: string
  metric_value: string
  paper_title?: string
  arxiv_id?: string
  extracted_date: string
}

// Search configuration
export const SEARCH_CONFIG = {
  limit: 20,
  attributesToHighlight: ['title', 'abstract', 'authors'],
  attributesToCrop: ['abstract'],
  cropLength: 150,
  attributesToRetrieve: ['*'],
  matchingStrategy: 'last' as const
}

// Category mappings for PWC-style navigation
export const CATEGORY_MAPPINGS = {
  'cs.AI': 'Artificial Intelligence',
  'cs.LG': 'Machine Learning', 
  'cs.CV': 'Computer Vision',
  'cs.CL': 'Natural Language Processing',
  'cs.RO': 'Robotics',
  'cs.MA': 'Multiagent Systems',
  'stat.ML': 'Statistics ML',
  'eess.AS': 'Audio/Speech Processing'
}

// Helper function to search papers
export async function searchPapers(
  query: string, 
  filters?: Record<string, any>,
  options?: Partial<typeof SEARCH_CONFIG>
) {
  console.log('=== searchPapers called ===')
  console.log('Query:', query)
  console.log('Filters:', filters)
  console.log('Options:', options)
  
  try {
    const searchOptions = {
      ...SEARCH_CONFIG,
      ...options,
      filter: filters ? Object.entries(filters)
        .map(([key, value]) => Array.isArray(value) 
          ? `${key} IN [${value.map(v => `"${v}"`).join(', ')}]`
          : `${key} = "${value}"`
        ).join(' AND ') : undefined
    }
    
    console.log('Search options:', searchOptions)
    
    // Use Next.js API proxy to avoid CORS issues
    const response = await fetch(`/api/meilisearch?path=/indexes/${INDEXES.PAPERS}/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        q: query,
        ...searchOptions
      })
    })
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }
    
    const result = await response.json()
    console.log('Search result:', result)
    
    return result
  } catch (error) {
    console.error('=== Search error ===', error)
    throw error
  }
}

// Helper function to get paper by ArXiv ID
export async function getPaperByArxivId(arxivId: string): Promise<Paper | null> {
  const results = await searchPapers('', { arxiv_id: arxivId }, { limit: 1 })
  return results.hits.length > 0 ? results.hits[0] : null
}

// Helper function to get SOTA extractions for a paper
export async function getSOTAExtractions(arxivId: string): Promise<SOTAExtraction[]> {
  const index = meilisearchClient.index(INDEXES.EXTRACTIONS)
  const results = await index.search<SOTAExtraction>('', {
    filter: `arxiv_id = "${arxivId}"`,
    limit: 10
  })
  return results.hits
}

// Helper function to get trending papers (recent with high relevance)
export async function getTrendingPapers(limit = 10): Promise<Paper[]> {
  const index = meilisearchClient.index(INDEXES.PAPERS)
  const results = await index.search<Paper>('', {
    limit,
    sort: ['published_date:desc']
  })
  return results.hits
}

// Helper function to get category statistics
export async function getCategoryStats() {
  const stats: Record<string, number> = {}
  
  for (const [category, label] of Object.entries(CATEGORY_MAPPINGS)) {
    try {
      const results = await searchPapers('', { primary_category: category }, { limit: 1 })
      stats[label] = results.estimatedTotalHits || 0
    } catch (error) {
      console.error(`Error getting stats for ${category}:`, error)
      stats[label] = 0
    }
  }
  
  return stats
}
