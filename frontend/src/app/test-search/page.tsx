'use client'

import { useState } from 'react'
import Navigation from '@/components/Navigation'
import { meilisearchClient, INDEXES } from '@/lib/meilisearch'

export default function TestSearchPage() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const testConnection = async () => {
    try {
      console.log('Testing direct connection...')
      const response = await fetch('http://159.203.83.193/health')
      console.log('Health check response:', response)
      const data = await response.text()
      console.log('Health check data:', data)
      alert(`Connection test: ${response.status} - ${data}`)
    } catch (err) {
      console.error('Connection test failed:', err)
      alert(`Connection failed: ${err}`)
    }
  }

  const handleSearch = async () => {
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    
    try {
      console.log('=== Starting search ===')
      console.log('Searching for:', query)
      console.log('MeiliSearch config:', meilisearchClient.config)
      
      // Test direct API call first
      const directTest = await fetch('http://159.203.83.193/health')
      console.log('Direct health check status:', directTest.status)
      
      const index = meilisearchClient.index(INDEXES.PAPERS)
      console.log('Index created:', index)
      
      const searchResults = await index.search(query, {
        limit: 5
      })
      
      console.log('Search results:', searchResults)
      setResults(searchResults)
    } catch (err: any) {
      console.error('=== Search error ===', err)
      setError(`${err.name}: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-3xl font-bold mb-8">Test Search</h1>
          
          {/* Simple Search */}
          <div className="bg-white p-6 rounded-lg shadow mb-8">
            <div className="flex gap-4">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter search query..."
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
              <button
                onClick={handleSearch}
                disabled={loading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {loading ? 'Searching...' : 'Search'}
              </button>
              <button
                onClick={testConnection}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                Test Connection
              </button>
            </div>
          </div>

          {/* Connection Test */}
          <div className="bg-white p-6 rounded-lg shadow mb-8">
            <h2 className="text-xl font-semibold mb-4">Connection Info</h2>
            <div className="text-sm space-y-2">
              <div><strong>Host:</strong> {meilisearchClient.config.host}</div>
              <div><strong>Index:</strong> {INDEXES.PAPERS}</div>
              <div><strong>API Key:</strong> {meilisearchClient.config.apiKey ? 'Set' : 'Not set'}</div>
            </div>
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
              <h3 className="font-semibold text-red-900">Error:</h3>
              <p className="text-red-700">{error}</p>
            </div>
          )}

          {/* Results */}
          {results && (
            <div className="bg-white p-6 rounded-lg shadow">
              <h2 className="text-xl font-semibold mb-4">
                Results: {results.estimatedTotalHits} papers found
              </h2>
              <div className="space-y-4">
                {results.hits.map((paper: any, index: number) => (
                  <div key={index} className="border-b border-gray-200 pb-4">
                    <h3 className="font-semibold text-lg">{paper.title}</h3>
                    <p className="text-gray-600 mt-2">{paper.abstract?.substring(0, 200)}...</p>
                    <div className="text-sm text-gray-500 mt-2">
                      <span>Authors: {paper.authors}</span> | 
                      <span> Category: {paper.primary_category}</span> | 
                      <span> Date: {paper.published_date}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>
    </>
  )
}
