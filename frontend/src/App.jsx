import React, { useState } from 'react'
import { Routes, Route, useLocation } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import ChatPage from './pages/ChatPage'
import ManageDocsPage from './pages/ManageDocsPage'
import PDFViewer from './components/PDFViewer'
import TextViewer from './components/TextViewer'
import { ChatProvider } from './contexts/ChatContext'

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [viewingPDF, setViewingPDF] = useState(null)
  const [viewingText, setViewingText] = useState(null)
  const location = useLocation()

  const handleViewDocument = (filename) => {
    const fileExt = filename.split('.').pop().toLowerCase()
    
    if (fileExt === 'pdf') {
      setViewingPDF(filename)
    } else if (fileExt === 'txt') {
      setViewingText(filename)
    }
  }

  return (
    <ChatProvider>
      <div className="flex h-screen bg-gray-50">
        {/* Sidebar */}
        <Sidebar 
          isOpen={sidebarOpen} 
          onToggle={() => setSidebarOpen(!sidebarOpen)}
          currentPath={location.pathname}
          onViewDocument={handleViewDocument}
        />
        
        {/* Main Content */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Top Bar */}
          <header className="bg-white border-b border-gray-200 px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setSidebarOpen(!sidebarOpen)}
                  className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>
                <h1 className="text-xl font-semibold text-gray-900">
                  AI Chatbot RAG
                </h1>
              </div>
              
              <div className="flex items-center space-x-4">
                <span className="text-sm text-gray-500">
                  Document Management System
                </span>
              </div>
            </div>
          </header>
          
          {/* Page Content */}
          <main className="flex-1 overflow-auto">
            <Routes>
              <Route path="/" element={<ChatPage />} />
              <Route path="/chat" element={<ChatPage />} />
              <Route path="/documents" element={<ManageDocsPage />} />
            </Routes>
          </main>
        </div>
      </div>

      {/* Document Viewers */}
      {viewingPDF && (
        <PDFViewer
          filename={viewingPDF}
          onClose={() => setViewingPDF(null)}
        />
      )}

      {viewingText && (
        <TextViewer
          filename={viewingText}
          onClose={() => setViewingText(null)}
        />
      )}
    </ChatProvider>
  )
}

export default App
