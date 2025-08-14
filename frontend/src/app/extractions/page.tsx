'use client'

import { useState, useEffect } from 'react'
import Navigation from '@/components/Navigation'
import { meilisearchClient, INDEXES, type Paper } from '@/lib/meilisearch'
import { DocumentTextIcon, ChartBarIcon, CubeIcon, TableCellsIcon } from '@heroicons/react/24/outline'

interface SOTAExtraction {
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
    text_content?: string // Add this for the actual extracted text
  }
  extraction_status: string
  processing_time?: number
}

interface ExtractedPaper extends Paper {
  extraction: SOTAExtraction
}

export default function ExtractionsPage() {
  const [papers, setPapers] = useState<ExtractedPaper[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('all')
  const [totalHits, setTotalHits] = useState(0)

  const loadExtractions = async (filterType = 'all') => {
    setLoading(true)
    try {
      // Use proxy instead of direct MeiliSearch client
      let extractionFilter = 'extraction_status = "success"'
      if (filterType === 'with_content') {
        extractionFilter += ' AND extracted_sota EXISTS'
      } else if (filterType === 'deep_learning') {
        extractionFilter += ' AND category = "Deep Learning"'
      } else if (filterType === 'machine_translation') {
        extractionFilter += ' AND category = "Machine Translation"'
      }

      const response = await fetch(`/api/meilisearch?path=/indexes/${INDEXES.EXTRACTIONS}/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          q: '',
          filter: extractionFilter,
          limit: 100
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const extractionResults = await response.json()
      console.log('Extraction results:', extractionResults.hits.slice(0, 2)) // Debug

      // Transform the results to match our interface
      const enrichedPapers: ExtractedPaper[] = extractionResults.hits.map((extraction: any) => {
        return {
          meili_id: extraction.arxiv_id, // Use arxiv_id as unique ID
          arxiv_id: extraction.arxiv_id,
          title: extraction.title || 'Untitled',
          abstract: 'Abstract not available in extractions index',
          authors: 'Authors not available',
          primary_category: extraction.category || 'Unknown',
          categories: extraction.category || '',
          published_date: '2020-01-01', // Placeholder
          updated_date: '2020-01-01',
          extraction: {
            meili_id: extraction.arxiv_id,
            arxiv_id: extraction.arxiv_id,
            title: extraction.title,
            category: extraction.category,
            extracted_sota: {
              // Parse the raw text for basic info
              datasets: [], // Raw text doesn't have structured datasets
              metrics: [],  // Raw text doesn't have structured metrics
              models: [],   // Raw text doesn't have structured models
              text_content: extraction.extracted_sota?.substring(0, 1000) || '' // Show first 1000 chars
            },
            extraction_status: extraction.extraction_status,
            processing_time: undefined
          }
        } as ExtractedPaper
      })

      setPapers(enrichedPapers)
      setTotalHits(extractionResults.estimatedTotalHits || 0)
    } catch (error) {
      console.error('Error loading extractions:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadExtractions(filter)
  }, [filter])

  const extractionTypes = [
    { value: 'all', label: 'All Extractions', count: '10k+', icon: DocumentTextIcon },
    { value: 'with_content', label: 'With Extracted Content', count: '10k+', icon: ChartBarIcon },
    { value: 'deep_learning', label: 'Deep Learning', count: '1k+', icon: CubeIcon },
    { value: 'machine_translation', label: 'Machine Translation', count: '500+', icon: TableCellsIcon }
  ]

  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50">
        {/* Header */}
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="flex items-center gap-3 mb-6">
              <DocumentTextIcon className="h-8 w-8 text-purple-600" />
              <h1 className="text-3xl font-bold text-gray-900">
                SOTA Extractions
              </h1>
            </div>
            <p className="text-lg text-gray-600">
              Over 4,400 papers processed with Tesseract OCR to extract performance metrics, datasets, and models.
            </p>
            
            {/* Stats */}
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-purple-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-purple-700">4.4k+</div>
                <div className="text-sm text-purple-600">Papers Extracted</div>
              </div>
              <div className="bg-blue-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-blue-700">12.7/min</div>
                <div className="text-sm text-blue-600">Processing Rate</div>
              </div>
              <div className="bg-green-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-green-700">Tesseract</div>
                <div className="text-sm text-green-600">OCR Engine</div>
              </div>
              <div className="bg-orange-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-orange-700">Live</div>
                <div className="text-sm text-orange-600">Continuously Processing</div>
              </div>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid lg:grid-cols-4 gap-8">
            {/* Filters Sidebar */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h3 className="font-semibold text-gray-900 mb-4">Filter by Content</h3>
                <div className="space-y-2">
                  {extractionTypes.map(type => {
                    const IconComponent = type.icon
                    return (
                      <button
                        key={type.value}
                        onClick={() => setFilter(type.value)}
                        className={`w-full text-left p-3 rounded-lg transition-colors ${
                          filter === type.value
                            ? 'bg-purple-100 text-purple-900 border border-purple-200'
                            : 'hover:bg-gray-50'
                        }`}
                      >
                        <div className="flex items-center gap-2 mb-1">
                          <IconComponent className="h-4 w-4" />
                          <div className="font-medium">{type.label}</div>
                        </div>
                        <div className="text-sm text-gray-500">{type.count} papers</div>
                      </button>
                    )
                  })}
                </div>
              </div>
            </div>

            {/* Results */}
            <div className="lg:col-span-3">
              {loading ? (
                <div className="text-center py-12">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                  <p className="mt-4 text-gray-600">Loading extractions...</p>
                </div>
              ) : (
                <>
                  {/* Results Header */}
                  <div className="mb-6">
                    <p className="text-lg text-gray-900">
                      {totalHits.toLocaleString()} papers with extractions
                      {filter !== 'all' && (
                        <span className="text-gray-500"> ({extractionTypes.find(t => t.value === filter)?.label})</span>
                      )}
                    </p>
                  </div>

                  {/* Results Grid */}
                  {papers.length > 0 ? (
                    <div className="space-y-6">
                      {papers.map((paper, index) => (
                        <div key={paper.meili_id || paper.arxiv_id || index} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                          {/* Paper Info */}
                          <div className="mb-4">
                            <h3 className="text-lg font-semibold text-gray-900 mb-2">
                              {paper.title}
                            </h3>
                            <div className="flex items-center gap-4 text-sm text-gray-500 mb-3">
                              <span>📝 {paper.authors.split(',')[0]} et al.</span>
                              <span>📅 {new Date(paper.published_date).toLocaleDateString()}</span>
                              <span>🏷️ {paper.primary_category}</span>
                            </div>
                          </div>

                          {/* Extraction Results */}
                          <div className="border-t border-gray-100 pt-4">
                            <div className="bg-blue-50 rounded-lg p-4">
                              <div className="flex items-center gap-2 mb-2">
                                <DocumentTextIcon className="h-4 w-4 text-blue-600" />
                                <span className="font-medium text-blue-900">Extracted Content</span>
                                <span className="text-xs bg-blue-200 text-blue-800 px-2 py-1 rounded">
                                  {paper.extraction?.category || 'Unknown Category'}
                                </span>
                              </div>
                              
                              {paper.extraction?.extracted_sota?.text_content ? (
                                <div className="text-sm text-blue-800 bg-blue-100 p-3 rounded max-h-48 overflow-y-auto">
                                  {paper.extraction.extracted_sota.text_content}
                                  {paper.extraction.extracted_sota.text_content.length >= 1000 && (
                                    <div className="text-xs text-blue-600 mt-2">
                                      [Content truncated - showing first 1000 characters]
                                    </div>
                                  )}
                                </div>
                              ) : (
                                <div className="text-sm text-blue-600">
                                  No extracted content available
                                </div>
                              )}
                            </div>

                            {/* Processing Info */}
                            <div className="flex items-center gap-4 mt-4 text-xs text-gray-500">
                              <span>📄 Status: {paper.extraction?.extraction_status}</span>
                              <span>🏷️ Category: {paper.extraction?.category}</span>
                              <span>🆔 ArXiv: {paper.arxiv_id}</span>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-12">
                      <div className="text-gray-400">
                        <DocumentTextIcon className="mx-auto h-12 w-12" />
                      </div>
                      <h3 className="mt-2 text-sm font-medium text-gray-900">No extractions found</h3>
                      <p className="mt-1 text-sm text-gray-500">
                        Try selecting a different extraction type.
                      </p>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      </main>
    </>
  )
}
