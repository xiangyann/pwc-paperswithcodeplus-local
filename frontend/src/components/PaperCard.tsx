'use client'

import Link from 'next/link'
import { CalendarIcon, UserIcon, TagIcon, DocumentTextIcon } from '@heroicons/react/24/outline'
import { type Paper } from '@/lib/meilisearch'

interface PaperCardProps {
  paper: Paper
  showAbstract?: boolean
}

export default function PaperCard({ paper, showAbstract = true }: PaperCardProps) {
  // Parse authors string into array - handle undefined/null safely
  const authors = (paper.authors || '').split(', ').slice(0, 3).filter(Boolean) // Show max 3 authors
  const hasMoreAuthors = (paper.authors || '').split(', ').length > 3
  
  // Parse categories - handle undefined/null safely, show more categories
  const categories = (paper.categories || paper.primary_category || '').split(', ').slice(0, 6).filter(Boolean)
  
  // Format date
  const publishedDate = new Date(paper.published_date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })

  // Generate ArXiv URL
  const arxivUrl = `https://arxiv.org/abs/${paper.arxiv_id}`
  const pdfUrl = `https://arxiv.org/pdf/${paper.arxiv_id}.pdf`

  return (
    <div className="bg-white border border-gray-300 rounded-lg p-6 shadow-md hover:shadow-lg transition-shadow">
      {/* Paper Title */}
      <div className="mb-4">
        <Link 
          href={`/paper/${paper.arxiv_id}`}
          className="text-xl font-bold text-gray-900 hover:text-blue-600 transition-colors line-clamp-2 leading-tight"
        >
          {paper.title || 'Untitled Paper'}
        </Link>
      </div>

      {/* Authors */}
      <div className="mb-4 flex items-start gap-2">
        <UserIcon className="h-5 w-5 text-gray-500 mt-1 flex-shrink-0" />
        <div className="text-sm font-medium text-gray-700">
          {authors.map((author, index) => (
            <span key={index}>
              <Link href={`/search?author=${encodeURIComponent(author.trim())}`} className="text-gray-800 hover:text-blue-600 font-medium">
                {author.trim()}
              </Link>
              {index < authors.length - 1 && ', '}
            </span>
          ))}
          {hasMoreAuthors && (
            <span className="text-gray-500 font-normal"> and others</span>
          )}
        </div>
      </div>

      {/* Abstract */}
      {showAbstract && paper.abstract && (
        <div className="mb-4 bg-gray-50 p-4 rounded-lg border">
          <p className="text-sm text-gray-800 line-clamp-3 leading-relaxed">
            {paper.abstract}
          </p>
        </div>
      )}

      {/* Categories */}
      <div className="mb-5 flex items-center gap-2">
        <TagIcon className="h-5 w-5 text-gray-500 flex-shrink-0" />
        <div className="flex flex-wrap gap-2">
          {categories.map((category, index) => (
            <Link
              key={index}
              href={`/category/${category.trim()}`}
              className="inline-block px-3 py-1 text-sm font-medium bg-blue-100 text-blue-800 rounded-full hover:bg-blue-200 transition-colors border border-blue-200"
            >
              {category.trim()}
            </Link>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between text-sm border-t border-gray-200 pt-4">
        {/* Published Date */}
        <div className="flex items-center gap-2">
          <CalendarIcon className="h-5 w-5 text-gray-500" />
          <span className="text-gray-700 font-medium">{publishedDate}</span>
        </div>

        {/* Links */}
        <div className="flex items-center gap-4">
          <Link
            href={arxivUrl}
            target="_blank"
            className="flex items-center gap-2 text-blue-600 hover:text-blue-800 transition-colors font-medium"
          >
            <DocumentTextIcon className="h-5 w-5" />
            <span>ArXiv</span>
          </Link>
          <Link
            href={pdfUrl}
            target="_blank"
            className="flex items-center gap-2 text-red-600 hover:text-red-800 transition-colors font-medium"
          >
            <DocumentTextIcon className="h-5 w-5" />
            <span>PDF</span>
          </Link>
        </div>
      </div>

      {/* ArXiv ID Badge */}
      <div className="mt-4 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <code className="text-sm bg-gray-100 px-3 py-1 rounded-full font-mono font-medium text-gray-800 border">
            {paper.arxiv_id}
          </code>
          <div className="text-sm text-gray-600 font-medium">
            {paper.primary_category}
          </div>
        </div>
      </div>
    </div>
  )
}
