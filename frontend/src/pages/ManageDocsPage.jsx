import React, { useEffect, useState } from 'react'
import {
  Upload,
  FileText,
  Trash2,
  Download,
  Eye,
  RefreshCw,
  AlertCircle,
  CheckCircle,
  File
} from 'lucide-react'
import { documentsAPI } from '../services/api'
import PDFViewer from '../components/PDFViewer'
import TextViewer from '../components/TextViewer'

const ManageDocsPage = () => {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [viewingPDF, setViewingPDF] = useState(null)
  const [viewingText, setViewingText] = useState(null)

  const fetchDocuments = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await documentsAPI.getDocuments()
      setDocuments(data)
    } catch (err) {
      setError('Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  const handleUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return
    try {
      await documentsAPI.uploadDocument(file)
      fetchDocuments()
    } catch (err) {
      setError('Failed to upload document')
    }
  }

  const handleDelete = async (filename) => {
    try {
      await documentsAPI.deleteDocument(filename)
      fetchDocuments()
    } catch (err) {
      setError('Failed to delete document')
    }
  }

  const handleView = async (filename) => {
    try {
      const fileExt = filename.split('.').pop().toLowerCase()
      
      if (fileExt === 'pdf') {
        // Mở PDF viewer modal
        setViewingPDF(filename)
      } else if (fileExt === 'txt') {
        // Mở text viewer modal
        setViewingText(filename)
      } else {
        setError('File type not supported for viewing')
      }
    } catch (err) {
      setError('Failed to view document')
    }
  }

  const handleDownload = async (filename) => {
    try {
      // Sử dụng fetch trực tiếp để download
      const response = await fetch(`/api/documents/${filename}/download`)
      if (!response.ok) {
        throw new Error('Failed to download')
      }
      
      // Lấy tên file gốc từ header hoặc sử dụng filename hiện tại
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

  const getFileIcon = (fileType) => {
    switch (fileType) {
      case 'pdf':
        return <File className="w-5 h-5 text-red-500" />
      case 'txt':
        return <FileText className="w-5 h-5 text-blue-500" />
      default:
        return <File className="w-5 h-5 text-gray-500" />
    }
  }

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Manage Documents</h1>
        <div className="flex items-center space-x-2">
          <label className="cursor-pointer bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition">
            <Upload className="inline mr-2 w-4 h-4" />
            Upload
            <input type="file" className="hidden" onChange={handleUpload} />
          </label>
          <button
            onClick={fetchDocuments}
            className="p-2 rounded-lg border hover:bg-gray-100"
          >
            <RefreshCw className="w-5 h-4" />
          </button>
        </div>
      </div>

      {/* Statistics Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white p-4 rounded-lg border shadow-sm">
          <div className="flex items-center">
            <File className="w-8 h-8 text-blue-500" />
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-600">Total Documents</p>
              <p className="text-2xl font-bold text-gray-900">{documents.length}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-white p-4 rounded-lg border shadow-sm">
          <div className="flex items-center">
            <FileText className="w-8 h-8 text-green-500" />
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-600">Text Files</p>
              <p className="text-2xl font-bold text-gray-900">
                {documents.filter(d => d.file_type === 'txt').length}
              </p>
            </div>
          </div>
        </div>
        
        <div className="bg-white p-4 rounded-lg border shadow-sm">
          <div className="flex items-center">
            <File className="w-8 h-8 text-red-500" />
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-600">PDF Files</p>
              <p className="text-2xl font-bold text-gray-900">
                {documents.filter(d => d.file_type === 'pdf').length}
              </p>
            </div>
          </div>
        </div>
        
        <div className="bg-white p-4 rounded-lg border shadow-sm">
          <div className="flex items-center">
            <CheckCircle className="w-8 h-8 text-purple-500" />
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-600">Total Size</p>
              <p className="text-2xl font-bold text-gray-900">
                {documents.reduce((sum, doc) => sum + doc.size_mb, 0).toFixed(1)} MB
              </p>
            </div>
          </div>
        </div>
      </div>

      {loading && (
        <div className="flex items-center space-x-2 text-blue-500">
          <RefreshCw className="animate-spin w-5 h-5" />
          <span>Loading...</span>
        </div>
      )}

      {error && (
        <div className="flex items-center space-x-2 text-red-500 mb-4">
          <AlertCircle className="w-5 h-5" />
          <span>{error}</span>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {documents.map((doc) => (
          <div
            key={doc.filename}
            className="border rounded-lg p-4 hover:shadow-md transition min-h-[120px] flex flex-col"
          >
            <div className="flex items-start space-x-3 flex-1">
              <div className="flex-shrink-0 mt-1">
                {getFileIcon(doc.file_type)}
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-sm truncate" title={doc.original_filename || doc.filename}>
                  {doc.original_filename || doc.filename}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {doc.size_mb.toFixed(2)} MB
                </p>
                {doc.chunks_in_rag > 0 && (
                  <p className="text-xs text-green-600 mt-1">
                    {doc.chunks_in_rag} chunks in RAG
                  </p>
                )}
              </div>
            </div>
            <div className="flex items-center justify-end space-x-1 mt-3 pt-2 border-t border-gray-100">
              <button 
                onClick={() => handleView(doc.filename)}
                className="p-1.5 text-green-600 hover:bg-green-50 rounded transition-colors"
                title="View document"
              >
                <Eye className="w-4 h-4" />
              </button>
              <button 
                onClick={() => handleDownload(doc.filename)}
                className="p-1.5 text-blue-600 hover:bg-blue-50 rounded transition-colors"
                title="Download document"
              >
                <Download className="w-4 h-4" />
              </button>
              <button
                onClick={() => handleDelete(doc.filename)}
                className="p-1.5 text-red-600 hover:bg-red-50 rounded transition-colors"
                title="Delete document"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          </div>
        ))}
      </div>

      {documents.length === 0 && !loading && (
        <div className="flex flex-col items-center text-gray-500 mt-12">
          <CheckCircle className="w-12 h-12 mb-2" />
          <p>No documents found. Upload some to get started.</p>
        </div>
      )}

      {/* PDF Viewer Modal */}
      {viewingPDF && (
        <PDFViewer
          filename={viewingPDF}
          onClose={() => setViewingPDF(null)}
        />
      )}

      {/* Text Viewer Modal */}
      {viewingText && (
        <TextViewer
          filename={viewingText}
          onClose={() => setViewingText(null)}
        />
      )}
    </div>
  )
}

export default ManageDocsPage