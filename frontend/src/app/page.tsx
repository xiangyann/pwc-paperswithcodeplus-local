import Navigation from '@/components/Navigation'
import Link from 'next/link'
import { ChartBarIcon, DocumentTextIcon, CubeIcon, MagnifyingGlassIcon } from '@heroicons/react/24/outline'

export default function Home() {
  return (
    <>
      <Navigation />
      <main className="min-h-screen bg-gray-50">
        {/* Hero Section */}
        <section className="bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            <div className="text-center">
              <h1 className="text-4xl font-bold text-gray-900 sm:text-5xl md:text-6xl">
                AI/ML Paper Discovery
              </h1>
              <p className="mt-3 max-w-md mx-auto text-base text-gray-500 sm:text-lg md:mt-5 md:text-xl md:max-w-3xl">
                Search and explore our collection of AI/ML research papers with advanced classification and extraction. 
              </p>
              
              {/* Stats */}
              <div className="mt-8 grid grid-cols-3 gap-4 max-w-md mx-auto">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">503k</div>
                  <div className="text-sm text-gray-500">Papers</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">23k</div>
                  <div className="text-sm text-gray-500">ML Classified</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600">10k</div>
                  <div className="text-sm text-gray-500">SOTA Extracted</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Search Section */}
        <section className="bg-gray-50 py-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center">
              <Link
                href="/search"
                className="inline-flex items-center gap-2 px-8 py-4 bg-blue-600 text-white font-medium text-lg rounded-lg hover:bg-blue-700 transition-colors"
              >
                <MagnifyingGlassIcon className="h-6 w-6" />
                Search Papers
              </Link>
            </div>
          </div>
        </section>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="grid lg:grid-cols-2 gap-8">
            {/* Data Overview */}
            <div className="space-y-6">
              <h2 className="text-2xl font-bold text-gray-900">What's in our collection?</h2>
              
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Data Sources
                </h3>
                <div className="space-y-4">
                  <div className="flex items-start gap-3">
                    <div className="w-2 h-2 bg-blue-500 rounded-full mt-2 flex-shrink-0"></div>
                    <div>
                      <div className="font-medium text-gray-900">ArXiv Papers (503k+)</div>
                      <div className="text-sm text-gray-600">Complete collection from physics, mathematics, computer science, and more</div>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <div className="w-2 h-2 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                    <div>
                      <div className="font-medium text-gray-900">ML Classifications (23k)</div>
                      <div className="text-sm text-gray-600">AI-powered relevance classification using DeepSeek</div>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <div className="w-2 h-2 bg-purple-500 rounded-full mt-2 flex-shrink-0"></div>
                    <div>
                      <div className="font-medium text-gray-900">SOTA Extractions (10k)</div>
                      <div className="text-sm text-gray-600">Performance metrics and content extracted via Tesseract OCR</div>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <div className="w-2 h-2 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                    <div>
                      <div className="font-medium text-gray-900">External Benchmarks (71)</div>
                      <div className="text-sm text-gray-600">Curated benchmark results from trusted sources</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Explore Data */}
            <div className="space-y-6">
              <h2 className="text-2xl font-bold text-gray-900">Explore by Data Type</h2>
              
              <div className="space-y-4">
                <Link
                  href="/search"
                  className="flex items-center gap-4 p-4 bg-white rounded-lg shadow-sm border border-gray-200 hover:border-blue-300 transition-colors"
                >
                  <MagnifyingGlassIcon className="h-8 w-8 text-blue-500" />
                  <div>
                    <div className="font-medium text-gray-900">Advanced Search</div>
                    <div className="text-sm text-gray-600">Search all 503k papers with filters</div>
                  </div>
                </Link>

                <Link
                  href="/classified"
                  className="flex items-center gap-4 p-4 bg-white rounded-lg shadow-sm border border-gray-200 hover:border-green-300 transition-colors"
                >
                  <ChartBarIcon className="h-8 w-8 text-green-500" />
                  <div>
                    <div className="font-medium text-gray-900">ML Classified Papers</div>
                    <div className="text-sm text-gray-600">23k DeepSeek classified papers</div>
                  </div>
                </Link>

                <Link
                  href="/extractions"
                  className="flex items-center gap-4 p-4 bg-white rounded-lg shadow-sm border border-gray-200 hover:border-purple-300 transition-colors"
                >
                  <DocumentTextIcon className="h-8 w-8 text-purple-500" />
                  <div>
                    <div className="font-medium text-gray-900">SOTA Extractions</div>
                    <div className="text-sm text-gray-600">10k papers with extracted content</div>
                  </div>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </main>
    </>
  )
}
