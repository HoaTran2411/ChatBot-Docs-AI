import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { 
  MessageSquare, 
  FileText, 
  Plus, 
  Search, 
  Trash2,
  Settings,
  HelpCircle
} from 'lucide-react'
import { useChat } from '../contexts/ChatContext'

const Sidebar = ({ isOpen, onToggle, currentPath, onViewDocument }) => {
  const navigate = useNavigate()
  const { clearChat, documents } = useChat()

  const handleNewChat = () => {
    clearChat()
    navigate('/chat')
  }

  const handleManageDocuments = () => {
    navigate('/documents')
  }

  const handleDocumentClick = (filename) => {
    if (onViewDocument) {
      onViewDocument(filename)
    }
  }

  const isActive = (path) => {
    return currentPath === path
  }

  if (!isOpen) {
    return (
      <div className="w-16 bg-gray-900 flex flex-col items-center py-4">
        <button
          onClick={onToggle}
          className="p-2 text-gray-400 hover:text-white transition-colors"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7M5 5l7 7-7 7" />
          </svg>
        </button>
      </div>
    )
  }

  return (
    <div className="w-64 bg-gray-900 flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
            <MessageSquare className="w-5 h-5 text-white" />
          </div>
          <h1 className="text-white font-semibold text-lg">AI Chatbot RAG</h1>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2">
        {/* New Chat */}
        <button
          onClick={handleNewChat}
          className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors"
        >
          <Plus className="w-5 h-5" />
          <span>New Chat</span>
        </button>

        {/* Search Chats */}
        <button className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors">
          <Search className="w-5 h-5" />
          <span>Search Chats</span>
        </button>

        {/* Manage Documents */}
        <button
          onClick={handleManageDocuments}
          className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg transition-colors ${
            isActive('/documents') 
              ? 'bg-gray-800 text-white' 
              : 'text-gray-300 hover:bg-gray-800 hover:text-white'
          }`}
        >
          <FileText className="w-5 h-5" />
          <span>Manage Documents</span>
        </button>

        {/* Divider */}
        <div className="border-t border-gray-700 my-4"></div>

        {/* Recent Documents */}
        <div className="space-y-1">
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-3 mb-2">
            Recent Documents
          </h3>
          {documents.slice(0, 5).map((doc) => (
            <button
              key={doc.filename}
              onClick={() => handleDocumentClick(doc.filename)}
              className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors text-sm"
              title={`View ${doc.original_filename || doc.filename}`}
            >
              <FileText className="w-4 h-4" />
              <span className="truncate">{doc.original_filename || doc.filename}</span>
            </button>
          ))}
          {documents.length === 0 && (
            <p className="text-gray-500 text-sm px-3">No documents yet</p>
          )}
        </div>
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-700 space-y-2">
        {/* Settings */}
        <button className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors">
          <Settings className="w-5 h-5" />
          <span>Settings</span>
        </button>

        {/* Help */}
        <button className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors">
          <HelpCircle className="w-5 h-5" />
          <span>Help</span>
        </button>

        {/* Collapse Button */}
        <button
          onClick={onToggle}
          className="w-full flex items-center space-x-3 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
          </svg>
          <span>Collapse</span>
        </button>
      </div>
    </div>
  )
}

export default Sidebar
