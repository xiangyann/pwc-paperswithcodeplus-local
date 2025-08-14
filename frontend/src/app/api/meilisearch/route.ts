import { NextRequest, NextResponse } from 'next/server'

const MEILISEARCH_HOST = 'http://159.203.83.193'
const MEILISEARCH_API_KEY = 'gbqmdIQG4PhscJXhl2QbcfbTslbm+knl9m/tuLXTK3Y='

export async function GET(request: NextRequest) {
  try {
    const url = new URL(request.url)
    const path = url.searchParams.get('path') || '/health'
    
    const response = await fetch(`${MEILISEARCH_HOST}${path}`, {
      headers: {
        'Authorization': `Bearer ${MEILISEARCH_API_KEY}`,
        'Content-Type': 'application/json',
      },
    })
    
    const data = await response.json()
    
    return NextResponse.json(data, {
      status: response.status,
      headers: {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization',
      },
    })
  } catch (error) {
    console.error('Proxy error:', error)
    return NextResponse.json({ error: 'Proxy failed' }, { status: 500 })
  }
}

export async function POST(request: NextRequest) {
  try {
    const url = new URL(request.url)
    const path = url.searchParams.get('path') || '/search'
    const body = await request.json()
    
    console.log('=== MeiliSearch Proxy POST ===')
    console.log('Path:', path)
    console.log('Request body:', JSON.stringify(body, null, 2))
    console.log('Full URL:', `${MEILISEARCH_HOST}${path}`)
    
    const response = await fetch(`${MEILISEARCH_HOST}${path}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${MEILISEARCH_API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })
    
    console.log('MeiliSearch response status:', response.status)
    
    if (!response.ok) {
      const errorText = await response.text()
      console.error('MeiliSearch error response:', errorText)
      return NextResponse.json({ 
        error: 'MeiliSearch error', 
        status: response.status,
        message: errorText 
      }, { status: response.status })
    }
    
    const data = await response.json()
    console.log('MeiliSearch response data keys:', Object.keys(data))
    
    return NextResponse.json(data, {
      status: response.status,
      headers: {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization',
      },
    })
  } catch (error) {
    console.error('Proxy POST error:', error)
    return NextResponse.json({ 
      error: 'Proxy POST failed', 
      details: error instanceof Error ? error.message : String(error) 
    }, { status: 500 })
  }
}

export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, {
    status: 200,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    },
  })
}
