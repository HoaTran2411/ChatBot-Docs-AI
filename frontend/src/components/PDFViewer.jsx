import React, { useState, useEffect } from 'react'
import { X, Download, ZoomIn, ZoomOut, RotateCw } from 'lucide-react'

const PDFViewer = ({ filename, onClose }) => {
  const [pdfUrl, setPdfUrl] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [scale, setScale] = useState(1.0)
  const [rotation, setRotation] = useState(0)
  const [originalFilename, setOriginalFilename] = useState('')

  useEffect(() => {
    const loadPDF = async () => {
      try {
        setLoading(true)
        
        // First, get document info to get original filename
        try {
          const docResponse = await fetch(`/api/documents`)
          if (docResponse.ok) {
            const documents = await docResponse.json()
            console.log('PDFViewer: All documents:', documents)
            console.log('PDFViewer: Looking for filename:', filename)
            
            const doc = documents.find(d => d.filename === filename)
            console.log('PDFViewer: Found document:', doc)
            
            if (doc && doc.original_filename) {
              setOriginalFilename(doc.original_filename)
              console.log('PDFViewer: Set original filename to:', doc.original_filename)
            } else {
              console.log('PDFViewer: No original filename found, document:', doc)
              // Set a fallback name that's more user-friendly
              setOriginalFilename(`Document.${filename.split('.').pop() || 'pdf'}`)
            }
          } else {
            console.log('PDFViewer: Failed to fetch documents:', docResponse.status)
          }
        } catch (docErr) {
          console.error('PDFViewer: Error fetching documents:', docErr)
        }
        
        // Then load PDF content
        const response = await fetch(`/api/documents/${filename}/view`)
        if (!response.ok) {
          throw new Error(`Failed to load PDF: ${response.status} ${response.statusText}`)
        }
        
        // Check if response is actually a PDF
        const contentType = response.headers.get('content-type')
        if (!contentType || !contentType.includes('application/pdf')) {
          throw new Error(`Invalid content type: ${contentType}`)
        }
        
        // Try to get original filename from Content-Disposition header
        const contentDisposition = response.headers.get('content-disposition')
        if (contentDisposition) {
          const filenameMatch = contentDisposition.match(/filename="(.+)"/)
          if (filenameMatch && filenameMatch[1]) {
            const headerFilename = filenameMatch[1]
            console.log('PDFViewer: Found filename in header:', headerFilename)
            if (headerFilename !== filename) {
              setOriginalFilename(headerFilename)
            }
          }
        }
        
        const blob = await response.blob()
        const url = URL.createObjectURL(blob)
        setPdfUrl(url)
        console.log('PDFViewer: PDF loaded successfully, URL created:', url)
      } catch (err) {
        console.error('PDFViewer: Error loading PDF:', err)
        setError(`Failed to load PDF document: ${err.message}`)
      } finally {
        setLoading(false)
      }
    }

    if (filename) {
      loadPDF()
    }

    return () => {
      if (pdfUrl) {
        URL.revokeObjectURL(pdfUrl)
      }
    }
  }, [filename])

  const handleDownload = async () => {
    try {
      const response = await fetch(`/api/documents/${filename}/download`)
      if (!response.ok) {
        throw new Error('Failed to download')
      }
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = originalFilename || filename
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError('Failed to download document')
    }
  }

  const handleZoomIn = () => {
    setScale(prev => Math.min(prev + 0.2, 3.0))
  }

  const handleZoomOut = () => {
    setScale(prev => Math.max(prev - 0.2, 0.5))
  }

  const handleRotate = () => {
    setRotation(prev => (prev + 90) % 360)
  }

  const handleReset = () => {
    setScale(1.0)
    setRotation(0)
  }

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 flex items-center space-x-3">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
          <span>Loading PDF...</span>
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
          <h2 className="text-lg font-semibold text-gray-800 truncate">
            {originalFilename || filename}
          </h2>
          <div className="flex items-center space-x-2">
            {/* Zoom controls */}
            <button
              onClick={handleZoomOut}
              className="p-2 hover:bg-gray-100 rounded"
              title="Zoom Out"
            >
              <ZoomOut className="w-4 h-4" />
            </button>
            <span className="text-sm text-gray-600 min-w-[60px] text-center">
              {Math.round(scale * 100)}%
            </span>
            <button
              onClick={handleZoomIn}
              className="p-2 hover:bg-gray-100 rounded"
              title="Zoom In"
            >
              <ZoomIn className="w-4 h-4" />
            </button>
            
            {/* Rotate */}
            <button
              onClick={handleRotate}
              className="p-2 hover:bg-gray-100 rounded"
              title="Rotate"
            >
              <RotateCw className="w-4 h-4" />
            </button>
            
            {/* Reset */}
            <button
              onClick={handleReset}
              className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded"
              title="Reset View"
            >
              Reset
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
        
        {/* PDF Content */}
        <div className="flex-1 overflow-auto p-4">
          <div 
            className="mx-auto"
            style={{
              transform: `scale(${scale}) rotate(${rotation}deg)`,
              transformOrigin: 'center center'
            }}
          >
            <iframe
              src={pdfUrl}
              className="border border-gray-300 rounded"
              style={{
                width: '800px',
                height: '600px'
              }}
              title={originalFilename || filename}
            />
          </div>
        </div>
      </div>
    </div>
  )
}

export default PDFViewer
