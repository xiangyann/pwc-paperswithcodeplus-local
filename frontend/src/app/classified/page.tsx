'use client'

import { useState, useEffect } from 'react'
import Navigation from '@/components/Navigation'
import PaperCard from '@/components/PaperCard'
import { meilisearchClient, INDEXES, type Paper } from '@/lib/meilisearch'
import { ChartBarIcon, AdjustmentsHorizontalIcon } from '@heroicons/react/24/outline'

interface ClassifiedPaper extends Paper {
  classification_type: string
  confidence_score?: number
  classified_date: string
}

export default function ClassifiedPage() {
  const [papers, setPapers] = useState<ClassifiedPaper[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('all')
  const [totalHits, setTotalHits] = useState(0)

  const loadClassifiedPapers = async (filterType = 'all') => {
    setLoading(true)
    try {
      // Use proxy instead of direct MeiliSearch client
      console.log('Loading classified papers with filter:', filterType)

      // Start with basic search to see if it works
      let searchBody: any = {
        q: '',
        limit: 20
      }

      // Only add filter for non-all types
      if (filterType !== 'all') {
        searchBody.filter = `classification_type = "${filterType}"`
        console.log('Added filter:', searchBody.filter)
      }

      console.log('Search request body:', JSON.stringify(searchBody, null, 2))

      const response = await fetch(`/api/meilisearch?path=/indexes/${INDEXES.CLASSIFICATIONS}/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(searchBody)
      })

      console.log('Response status:', response.status)

      if (!response.ok) {
        const errorText = await response.text()
        console.error('Response error:', errorText)
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const classResults = await response.json()
      console.log('Classification results:', classResults.hits.slice(0, 2)) // Debug

      // Transform the results to match our interface
      const enrichedPapers: ClassifiedPaper[] = classResults.hits.map((classification: any) => {
        return {
          meili_id: classification.arxiv_id, // Use arxiv_id as unique ID
          arxiv_id: classification.arxiv_id,
          title: classification.title || 'Untitled',
          abstract: 'Abstract not available in classifications index', // Abstract not in this index
          authors: 'Authors not available', // Authors not in this index  
          primary_category: 'Unknown', // Category not in this index
          categories: '',
          published_date: '2020-01-01', // Placeholder date
          updated_date: '2020-01-01',
          classification_type: classification.classification_type || 'unknown',
          confidence_score: classification.confidence_score,
          classified_date: '2024-01-01' // Placeholder
        } as ClassifiedPaper
      })

      setPapers(enrichedPapers)
      setTotalHits(classResults.estimatedTotalHits || 0)
    } catch (error) {
      console.error('Error loading classified papers:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadClassifiedPapers(filter)
  }, [filter])

  const classificationTypes = [
    { value: 'all', label: 'All Classifications', count: '23k+' },
    { value: 'known', label: 'Known Tasks/Methods', count: '15k+' },
    { value: 'dynamic', label: 'Dynamic Classification', count: '8k+' }
  ]

  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50">
        {/* Header */}
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="flex items-center gap-3 mb-6">
              <ChartBarIcon className="h-8 w-8 text-green-600" />
              <h1 className="text-3xl font-bold text-gray-900">
                ML Classified Papers
              </h1>
            </div>
            <p className="text-lg text-gray-600">
              Over 21,000 papers classified by DeepSeek AI for machine learning relevance and topics.
            </p>
            
            {/* Stats */}
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-green-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-green-700">21k+</div>
                <div className="text-sm text-green-600">Papers Classified</div>
              </div>
              <div className="bg-blue-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-blue-700">77.3/min</div>
                <div className="text-sm text-blue-600">Processing Rate</div>
              </div>
              <div className="bg-purple-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-purple-700">DeepSeek</div>
                <div className="text-sm text-purple-600">AI Classifier</div>
              </div>
              <div className="bg-orange-50 rounded-lg p-4">
                <div className="text-2xl font-bold text-orange-700">Live</div>
                <div className="text-sm text-orange-600">Continuously Updated</div>
              </div>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid lg:grid-cols-4 gap-8">
            {/* Filters Sidebar */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-xl shadow-md border border-gray-300 p-6">
                <div className="flex items-center gap-3 mb-6">
                  <AdjustmentsHorizontalIcon className="h-6 w-6 text-gray-600" />
                  <h3 className="font-bold text-gray-900 text-lg">Filter by Type</h3>
                </div>
                <div className="space-y-3">
                  {classificationTypes.map(type => (
                    <button
                      key={type.value}
                      onClick={() => setFilter(type.value)}
                      className={`w-full text-left p-4 rounded-lg transition-all duration-200 border ${
                        filter === type.value
                          ? 'bg-green-100 text-green-900 border-green-300 shadow-md font-bold'
                          : 'hover:bg-gray-50 border-gray-200 text-gray-800'
                      }`}
                    >
                      <div className="font-bold text-base">{type.label}</div>
                      <div className="text-sm text-gray-600 font-medium">{type.count} papers</div>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Results */}
            <div className="lg:col-span-3">
              {loading ? (
                <div className="text-center py-12">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto"></div>
                  <p className="mt-4 text-gray-600">Loading classified papers...</p>
                </div>
              ) : (
                <>
                  {/* Results Header */}
                  <div className="mb-6">
                    <p className="text-lg text-gray-900">
                      {totalHits.toLocaleString()} classified papers
                      {filter !== 'all' && (
                        <span className="text-gray-500"> in {classificationTypes.find(t => t.value === filter)?.label}</span>
                      )}
                    </p>
                  </div>

                  {/* Results Grid */}
                  {papers.length > 0 ? (
                    <div className="space-y-8">
                      {papers.map((paper, index) => (
                        <div key={paper.meili_id || paper.arxiv_id || index} className="bg-white rounded-xl shadow-md border border-gray-300 p-8 hover:shadow-lg transition-shadow">
                          <div className="flex items-start justify-between mb-6">
                            <div className="flex-1">
                              <h3 className="text-xl font-bold text-gray-900 mb-4 leading-tight">
                                {paper.title}
                              </h3>
                              <div className="bg-gray-50 p-4 rounded-lg border mb-4">
                                <p className="text-gray-800 text-sm leading-relaxed">
                                  {paper.abstract.length > 300 
                                    ? `${paper.abstract.substring(0, 300)}...` 
                                    : paper.abstract}
                                </p>
                              </div>
                              <div className="flex items-center gap-6 text-sm text-gray-700 mb-4">
                                <span className="font-medium">� {paper.authors.split(',')[0]} et al.</span>
                                <span className="font-medium">📅 {new Date(paper.published_date).toLocaleDateString()}</span>
                                <span className="font-medium">🏷️ {paper.primary_category}</span>
                              </div>
                            </div>
                          </div>
                          
                          {/* Classification Info */}
                          <div className="flex items-center gap-4 pt-6 border-t border-gray-200">
                            <div className="bg-green-100 text-green-800 px-4 py-2 rounded-full text-sm font-bold border border-green-200">
                              {paper.classification_type.replace('_', ' ').toUpperCase()}
                            </div>
                            {paper.confidence_score && (
                              <div className="text-sm text-gray-700 font-medium bg-gray-100 px-3 py-1 rounded-full">
                                Confidence: {(paper.confidence_score * 100).toFixed(1)}%
                              </div>
                            )}
                            <div className="text-sm text-gray-600 font-medium">
                              Classified: {new Date(paper.classified_date).toLocaleDateString()}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-12">
                      <div className="text-gray-400">
                        <ChartBarIcon className="mx-auto h-12 w-12" />
                      </div>
                      <h3 className="mt-2 text-sm font-medium text-gray-900">No classified papers found</h3>
                      <p className="mt-1 text-sm text-gray-500">
                        Try selecting a different classification type.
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
