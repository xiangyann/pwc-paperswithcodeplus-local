'use client'

import { useState, useEffect } from 'react'
import { StarIcon, FireIcon } from '@heroicons/react/24/solid'
import { CalendarIcon, UserIcon, ArrowTrendingUpIcon } from '@heroicons/react/24/outline'
import Link from 'next/link'
import { getTrendingPapers, type Paper } from '@/lib/meilisearch'

export default function TrendingPapers() {
  const [papers, setPapers] = useState<Paper[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadTrendingPapers = async () => {
      try {
        const trendingPapers = await getTrendingPapers(10)
        setPapers(trendingPapers)
      } catch (error) {
        console.error('Failed to load trending papers:', error)
      } finally {
        setLoading(false)
      }
    }

    loadTrendingPapers()
  }, [])

  if (loading) {
    return (
      <div className="space-y-6">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="animate-pulse">
            <div className="bg-gray-200 h-6 rounded w-3/4 mb-2"></div>
            <div className="bg-gray-200 h-4 rounded w-1/2 mb-2"></div>
            <div className="bg-gray-200 h-3 rounded w-full mb-1"></div>
            <div className="bg-gray-200 h-3 rounded w-full mb-1"></div>
            <div className="bg-gray-200 h-3 rounded w-2/3"></div>
          </div>
        ))}
      </div>
    )
  }

  // Generate mock trending metrics (stars/hour) for demo purposes
  const generateTrendingScore = (index: number) => {
    const baseScore = 15 - index * 2
    const variation = Math.random() * 5
    return (baseScore + variation).toFixed(2)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2 mb-6">
        <FireIcon className="h-6 w-6 text-orange-500" />
        <h2 className="text-2xl font-bold text-gray-900">Trending Research</h2>
      </div>

      {papers.map((paper, index) => {
        const authors = paper.authors.split(', ').slice(0, 2)
        const hasMoreAuthors = paper.authors.split(', ').length > 2
        const categories = paper.categories.split(', ').slice(0, 2)
        const trendingScore = generateTrendingScore(index)
        
        const publishedDate = new Date(paper.published_date).toLocaleDateString('en-US', {
          year: 'numeric',
          month: 'short',
          day: 'numeric'
        })

        return (
          <div key={paper.arxiv_id} className="border-b border-gray-200 pb-6 last:border-b-0">
            {/* Trending Badge */}
            <div className="flex items-center gap-2 mb-3">
              <div className="flex items-center gap-1 px-2 py-1 bg-orange-100 text-orange-800 rounded-full text-xs font-medium">
                <ArrowTrendingUpIcon className="h-3 w-3" />
                <span>{trendingScore} stars/hour</span>
              </div>
              <div className="text-xs text-gray-500">#{index + 1} trending</div>
            </div>

            {/* Paper Title */}
            <h3 className="text-lg font-semibold text-gray-900 mb-2 hover:text-blue-600">
              <Link href={`/paper/${paper.arxiv_id}`}>
                {paper.title}
              </Link>
            </h3>

            {/* GitHub/Code Link Simulation */}
            <div className="flex items-center gap-3 mb-2">
              <Link
                href={`https://github.com/search?q=${encodeURIComponent(paper.title)}`}
                target="_blank"
                className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900"
              >
                <div className="w-4 h-4 bg-gray-800 rounded"></div>
                <span>paperswithcode/{paper.arxiv_id.replace('.', '-')}</span>
              </Link>
              <div className="flex items-center gap-1 text-sm text-gray-500">
                <StarIcon className="h-4 w-4 text-yellow-400" />
                <span>{Math.floor(Math.random() * 1000) + 100}</span>
              </div>
            </div>

            {/* Authors */}
            <div className="flex items-center gap-2 mb-3 text-sm text-gray-600">
              <UserIcon className="h-4 w-4" />
              <span>
                {authors.join(', ')}
                {hasMoreAuthors && ' and others'}
              </span>
              <span>•</span>
              <div className="flex items-center gap-1">
                <CalendarIcon className="h-4 w-4" />
                <span>{publishedDate}</span>
              </div>
            </div>

            {/* Abstract */}
            <p className="text-sm text-gray-700 mb-3 line-clamp-3">
              {paper.abstract}
            </p>

            {/* Categories & SOTA Ranking */}
            <div className="flex items-center justify-between">
              <div className="flex flex-wrap gap-2">
                {categories.map((category, catIndex) => (
                  <Link
                    key={catIndex}
                    href={`/category/${category.trim()}`}
                    className="inline-block px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded hover:bg-blue-200"
                  >
                    {category.trim()}
                  </Link>
                ))}
              </div>
              
              {/* Mock SOTA ranking */}
              {index < 3 && (
                <div className="text-xs text-green-600 font-medium">
                  Ranked #{index + 1} on {categories[0]?.trim().split('.')[1]?.toUpperCase() || 'AI'}
                </div>
              )}
            </div>

            {/* ArXiv Link */}
            <div className="mt-3 flex justify-between items-center">
              <code className="text-xs bg-gray-100 px-2 py-1 rounded font-mono">
                {paper.arxiv_id}
              </code>
              <div className="flex gap-2">
                <Link
                  href={`https://arxiv.org/abs/${paper.arxiv_id}`}
                  target="_blank"
                  className="text-xs text-blue-600 hover:text-blue-800"
                >
                  Paper
                </Link>
                <Link
                  href={`https://arxiv.org/pdf/${paper.arxiv_id}.pdf`}
                  target="_blank"
                  className="text-xs text-red-600 hover:text-red-800"
                >
                  PDF
                </Link>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
