import React, { useState, useEffect } from 'react'
import { X, Download, Search, Copy, FileText } from 'lucide-react'

const TextViewer = ({ filename, onClose }) => {
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [currentSearchIndex, setCurrentSearchIndex] = useState(-1)
  const [originalFilename, setOriginalFilename] = useState('')

  useEffect(() => {
    const loadText = async () => {
      try {
        setLoading(true)
        
        // First, get document info to get original filename
        const docResponse = await fetch(`/api/documents`)
        if (docResponse.ok) {
          const documents = await docResponse.json()
          const doc = documents.find(d => d.filename === filename)
          if (doc && doc.original_filename) {
            setOriginalFilename(doc.original_filename)
          }
        }
        
        // Then load text content
        const response = await fetch(`/api/documents/${filename}/view`)
        if (!response.ok) {
          throw new Error('Failed to load text')
        }
        const text = await response.text()
        setContent(text)
      } catch (err) {
        setError('Failed to load text document')
      } finally {
        setLoading(false)
      }
    }

    if (filename) {
      loadText()
    }
  }, [filename])

  const handleDownload = async () => {
    try {
      const response = await fetch(`/api/documents/${filename}/download`)
      if (!response.ok) {
        throw new Error('Failed to download')
      }
      
      const contentDisposition = response.headers.get('content-disposition')
      let downloadFilename = filename
      
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename="(.+)"/)
        if (filenameMatch) {
          downloadFilename = filenameMatch[1]
        }
      }
      
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = downloadFilename
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError('Failed to download document')
    }
  }

  const handleCopyContent = () => {
    navigator.clipboard.writeText(content).then(() => {
      // Có thể thêm toast notification ở đây
      console.log('Content copied to clipboard')
    })
  }

  const handleSearch = () => {
    if (!searchTerm.trim()) {
      setSearchResults([])
      setCurrentSearchIndex(-1)
      return
    }

    const regex = new RegExp(searchTerm, 'gi')
    const matches = []
    let match

    while ((match = regex.exec(content)) !== null) {
      matches.push({
        index: match.index,
        text: match[0]
      })
    }

    setSearchResults(matches)
    setCurrentSearchIndex(matches.length > 0 ? 0 : -1)
  }

  const handleNextSearch = () => {
    if (searchResults.length === 0) return
    setCurrentSearchIndex((prev) => (prev + 1) % searchResults.length)
  }

  const handlePrevSearch = () => {
    if (searchResults.length === 0) return
    setCurrentSearchIndex((prev) => 
      prev === 0 ? searchResults.length - 1 : prev - 1
    )
  }

  const highlightSearchTerm = (text) => {
    if (!searchTerm.trim()) return text
    
    const regex = new RegExp(`(${searchTerm})`, 'gi')
    return text.replace(regex, '<mark class="bg-yellow-200">$1</mark>')
  }

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 flex items-center space-x-3">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
          <span>Loading text...</span>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 max-w-md">
          <div className="text-red-500 mb-4">{error}</div>
          <button
            onClick={onClose}
            className="bg-gray-500 text-white px-4 py-2 rounded hover:bg-gray-600"
          >
            Close
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-6xl max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <div className="flex items-center space-x-3">
            <FileText className="w-5 h-5 text-blue-500" />
            <h2 className="text-lg font-semibold text-gray-800 truncate">
              {originalFilename || filename}
            </h2>
          </div>
          <div className="flex items-center space-x-2">
            {/* Copy */}
            <button
              onClick={handleCopyContent}
              className="p-2 text-gray-600 hover:bg-gray-100 rounded"
              title="Copy content"
            >
              <Copy className="w-4 h-4" />
            </button>
            
            {/* Download */}
            <button
              onClick={handleDownload}
              className="p-2 text-blue-600 hover:bg-blue-50 rounded"
              title="Download"
            >
              <Download className="w-4 h-4" />
            </button>
            
            {/* Close */}
            <button
              onClick={onClose}
              className="p-2 hover:bg-gray-100 rounded"
              title="Close"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Search Bar */}
        <div className="p-4 border-b bg-gray-50">
          <div className="flex items-center space-x-2">
            <Search className="w-4 h-4 text-gray-500" />
            <input
              type="text"
              placeholder="Search in document..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={handleSearch}
              className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
            >
              Search
            </button>
            {searchResults.length > 0 && (
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <span>{searchResults.length} results</span>
                <button
                  onClick={handlePrevSearch}
                  className="px-2 py-1 bg-gray-200 rounded hover:bg-gray-300"
                  disabled={currentSearchIndex === -1}
                >
                  ↑
                </button>
                <button
                  onClick={handleNextSearch}
                  className="px-2 py-1 bg-gray-200 rounded hover:bg-gray-300"
                  disabled={currentSearchIndex === -1}
                >
                  ↓
                </button>
                <span>{currentSearchIndex + 1}/{searchResults.length}</span>
              </div>
            )}
          </div>
        </div>
        
        {/* Text Content */}
        <div className="flex-1 overflow-auto p-6">
          <div 
            className="prose max-w-none"
            dangerouslySetInnerHTML={{
              __html: highlightSearchTerm(content)
            }}
            style={{
              fontFamily: 'Courier New, monospace',
              fontSize: '14px',
              lineHeight: '1.6',
              whiteSpace: 'pre-wrap'
            }}
          />
        </div>
      </div>
    </div>
  )
}

export default TextViewer
