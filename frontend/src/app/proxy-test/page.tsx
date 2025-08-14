'use client'

import { useState } from 'react'
import Navigation from '@/components/Navigation'

export default function ProxyTestPage() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const testProxySearch = async () => {
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    
    try {
      console.log('=== Starting proxy search ===')
      console.log('Query:', query)
      
      const response = await fetch(`/api/meilisearch?path=/indexes/pwc_papers/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          q: query,
          limit: 5
        })
      })
      
      console.log('Response status:', response.status)
      console.log('Response headers:', [...response.headers.entries()])
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      console.log('Response data:', data)
      
      setResults(data)
    } catch (err: any) {
      console.error('=== Proxy search error ===', err)
      setError(`${err.name}: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  const testProxyHealth = async () => {
    try {
      const response = await fetch('/api/meilisearch?path=/health')
      const data = await response.json()
      alert(`Proxy health check: ${response.status} - ${JSON.stringify(data)}`)
    } catch (err) {
      alert(`Proxy health check failed: ${err}`)
    }
  }

  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-3xl font-bold mb-8">Proxy Test</h1>
          
          <div className="bg-white p-6 rounded-lg shadow mb-8">
            <div className="flex gap-4">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter search query..."
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                onKeyPress={(e) => e.key === 'Enter' && testProxySearch()}
              />
              <button
                onClick={testProxySearch}
                disabled={loading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {loading ? 'Searching...' : 'Proxy Search'}
              </button>
              <button
                onClick={testProxyHealth}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                Proxy Health
              </button>
            </div>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
              <h3 className="font-semibold text-red-900">Error:</h3>
              <p className="text-red-700">{error}</p>
            </div>
          )}

          {results && (
            <div className="bg-white p-6 rounded-lg shadow">
              <h2 className="text-xl font-semibold mb-4">
                Proxy Results: {results.estimatedTotalHits} papers found
              </h2>
              <div className="space-y-4">
                {results.hits?.map((paper: any, index: number) => (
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
