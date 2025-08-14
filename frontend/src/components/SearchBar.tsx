'use client'

import { useState, useEffect } from 'react'
import { MagnifyingGlassIcon, AdjustmentsHorizontalIcon } from '@heroicons/react/24/outline'
import { searchPapers, getCategoryStats, CATEGORY_MAPPINGS, type Paper } from '@/lib/meilisearch'

interface SearchBarProps {
  onResults: (papers: Paper[], totalHits: number) => void
  onLoading: (loading: boolean) => void
}

export default function SearchBar({ onResults, onLoading }: SearchBarProps) {
  const [query, setQuery] = useState('')
  const [filters, setFilters] = useState<{
    category?: string
    year?: string
    hasClassification?: boolean
    hasExtraction?: boolean
  }>({})
  const [showFilters, setShowFilters] = useState(false)
  const [categoryStats, setCategoryStats] = useState<Record<string, number>>({})

  useEffect(() => {
    // Load category statistics
    getCategoryStats().then(setCategoryStats)
  }, [])

  const handleSearch = async (searchQuery = query) => {
    if (!searchQuery.trim() && !filters.category && !filters.year) {
      return
    }

    onLoading(true)
    try {
      const searchFilters: Record<string, any> = {}
      
      if (filters.category) {
        const categoryKey = Object.entries(CATEGORY_MAPPINGS)
          .find(([_, label]) => label === filters.category)?.[0]
        if (categoryKey) {
          searchFilters.primary_category = categoryKey
        }
      }
      
      if (filters.year) {
        searchFilters.published_date = `${filters.year}*`
      }

      const results = await searchPapers(searchQuery, searchFilters, { limit: 50 })
      onResults(results.hits, results.estimatedTotalHits || 0)
    } catch (error) {
      console.error('Search error:', error)
      onResults([], 0)
    } finally {
      onLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  const clearFilters = () => {
    setFilters({})
    if (query.trim()) {
      handleSearch(query)
    }
  }

  return (
    <div className="w-full max-w-4xl mx-auto">
      {/* Main Search Bar */}
      <div className="relative">
        <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
          <MagnifyingGlassIcon className="h-5 w-5 text-gray-400" />
        </div>
        <input
          type="text"
          placeholder="Search papers, authors, abstracts..."
          className="block w-full pl-10 pr-12 py-3 border-2 border-gray-300 rounded-lg leading-5 bg-white text-gray-900 placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-medium"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={handleKeyPress}
        />
        <button
          onClick={() => setShowFilters(!showFilters)}
          className="absolute inset-y-0 right-0 pr-3 flex items-center hover:text-blue-600"
        >
          <AdjustmentsHorizontalIcon className="h-5 w-5 text-gray-400" />
        </button>
      </div>

      {/* Search Button */}
      <div className="mt-4 flex justify-center">
        <button
          onClick={() => handleSearch()}
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
        >
          Search Papers
        </button>
      </div>

      {/* Filters Panel */}
      {showFilters && (
        <div className="mt-4 p-4 bg-gray-50 rounded-lg border">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Category Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Category
              </label>
              <select
                value={filters.category || ''}
                onChange={(e) => setFilters(prev => ({
                  ...prev,
                  category: e.target.value || undefined
                }))}
                className="block w-full px-3 py-2 border-2 border-gray-300 rounded-md bg-white text-gray-900 font-medium focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">All Categories</option>
                {Object.entries(CATEGORY_MAPPINGS).map(([key, label]) => (
                  <option key={key} value={label}>
                    {label} ({categoryStats[label] || 0} papers)
                  </option>
                ))}
              </select>
            </div>

            {/* Year Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Year
              </label>
              <select
                value={filters.year || ''}
                onChange={(e) => setFilters(prev => ({
                  ...prev,
                  year: e.target.value || undefined
                }))}
                className="block w-full px-3 py-2 border-2 border-gray-300 rounded-md bg-white text-gray-900 font-medium focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">All Years</option>
                {Array.from({ length: 10 }, (_, i) => 2025 - i).map(year => (
                  <option key={year} value={year}>
                    {year}
                  </option>
                ))}
              </select>
            </div>

            {/* ML Classification Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                ML Classification
              </label>
              <select
                value={filters.hasClassification ? 'yes' : 'no'}
                onChange={(e) => setFilters(prev => ({
                  ...prev,
                  hasClassification: e.target.value === 'yes' ? true : undefined
                }))}
                className="block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="no">All Papers</option>
                <option value="yes">ML Classified Only (21k+)</option>
              </select>
            </div>

            {/* SOTA Extraction Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                SOTA Extraction
              </label>
              <select
                value={filters.hasExtraction ? 'yes' : 'no'}
                onChange={(e) => setFilters(prev => ({
                  ...prev,
                  hasExtraction: e.target.value === 'yes' ? true : undefined
                }))}
                className="block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="no">All Papers</option>
                <option value="yes">With Extractions Only (4.4k+)</option>
              </select>
            </div>
          </div>

          {/* Filter Actions */}
          <div className="mt-4 flex justify-between">
            <button
              onClick={clearFilters}
              className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800"
            >
              Clear Filters
            </button>
            <button
              onClick={() => handleSearch()}
              className="px-4 py-2 text-sm bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Apply Filters
            </button>
          </div>
        </div>
      )}

      {/* Active Filters Display */}
      {(filters.category || filters.year || filters.hasClassification || filters.hasExtraction) && (
        <div className="mt-2 flex flex-wrap gap-2">
          {filters.category && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs bg-blue-100 text-blue-800">
              {filters.category}
              <button
                onClick={() => setFilters(prev => ({ ...prev, category: undefined }))}
                className="ml-1 hover:text-blue-600"
              >
                ×
              </button>
            </span>
          )}
          {filters.year && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs bg-green-100 text-green-800">
              {filters.year}
              <button
                onClick={() => setFilters(prev => ({ ...prev, year: undefined }))}
                className="ml-1 hover:text-green-600"
              >
                ×
              </button>
            </span>
          )}
          {filters.hasClassification && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs bg-purple-100 text-purple-800">
              ML Classified
              <button
                onClick={() => setFilters(prev => ({ ...prev, hasClassification: undefined }))}
                className="ml-1 hover:text-purple-600"
              >
                ×
              </button>
            </span>
          )}
          {filters.hasExtraction && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs bg-orange-100 text-orange-800">
              With Extractions
              <button
                onClick={() => setFilters(prev => ({ ...prev, hasExtraction: undefined }))}
                className="ml-1 hover:text-orange-600"
              >
                ×
              </button>
            </span>
          )}
        </div>
      )}
    </div>
  )
}
