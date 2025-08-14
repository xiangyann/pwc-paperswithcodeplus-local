'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import Navigation from '@/components/Navigation'
import SearchBar from '@/components/SearchBar'
import PaperCard from '@/components/PaperCard'
import { type Paper } from '@/lib/meilisearch'

export default function SearchPage() {
  const [papers, setPapers] = useState<Paper[]>([])
  const [totalHits, setTotalHits] = useState(0)
  const [loading, setLoading] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)

  const searchParams = useSearchParams()
  const initialQuery = searchParams.get('q') || searchParams.get('author') || ''

  const handleSearchResults = (searchPapers: Paper[], searchTotalHits: number) => {
    setPapers(searchPapers)
    setTotalHits(searchTotalHits)
    setHasSearched(true)
  }

  const handleLoading = (loadingState: boolean) => {
    setLoading(loadingState)
  }

  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50">
        {/* Search Header */}
        <div className="bg-white border-b-2 border-gray-300">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
            <h1 className="text-4xl font-black text-gray-900 mb-6 tracking-tight">
              Search 503k+ Papers
            </h1>
            <p className="text-lg text-gray-700 mb-8 font-medium leading-relaxed">
              Search our collection of ArXiv papers with advanced filters. 
              <span className="font-bold text-green-700">23k+ are ML-classified</span>, <span className="font-bold text-blue-700">10k+ have extracted metrics</span>.
            </p>
            <SearchBar onResults={handleSearchResults} onLoading={handleLoading} />
          </div>
        </div>

        {/* Results */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {loading && (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
              <p className="mt-4 text-gray-600">Searching papers...</p>
            </div>
          )}

          {!loading && hasSearched && (
            <>
              {/* Results Header */}
              <div className="mb-6">
                <p className="text-xl font-bold text-gray-900">
                  {totalHits.toLocaleString()} papers found
                  {initialQuery && (
                    <span className="text-gray-600 font-medium"> for "{initialQuery}"</span>
                  )}
                </p>
              </div>

              {/* Results Grid */}
              {papers.length > 0 ? (
                <div className="space-y-8">
                  {papers.map((paper, index) => (
                    <PaperCard key={paper.meili_id || paper.arxiv_id || index} paper={paper} />
                  ))}
                </div>
              ) : (
                <div className="text-center py-12">
                  <div className="text-gray-400">
                    <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No papers found</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Try adjusting your search terms or filters.
                  </p>
                </div>
              )}
            </>
          )}

          {!loading && !hasSearched && (
            <div className="text-center py-12">
              <div className="text-gray-400">
                <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <h3 className="mt-2 text-sm font-medium text-gray-900">Start your search</h3>
              <p className="mt-1 text-sm text-gray-500">
                Enter keywords, author names, or topics to find relevant papers.
              </p>
            </div>
          )}
        </div>
      </main>
    </>
  )
}
