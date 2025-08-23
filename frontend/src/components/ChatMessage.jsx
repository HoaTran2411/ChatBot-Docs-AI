import React, { useState } from 'react'
import { Bot, User, AlertCircle, ChevronDown, ChevronUp, FileText, ExternalLink } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'
import { vi } from 'date-fns/locale'

const ChatMessage = ({ message }) => {
  const [showSources, setShowSources] = useState(false)
  const [expandedSource, setExpandedSource] = useState(null)

  const formatTimestamp = (timestamp) => {
    try {
      return formatDistanceToNow(new Date(timestamp), { 
        addSuffix: true, 
        locale: vi 
      })
    } catch {
      return 'Vừa xong'
    }
  }

  const renderMessageContent = () => {
    if (message.type === 'error') {
      return (
        <div className="flex items-start space-x-3">
          <div className="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center flex-shrink-0">
            <AlertCircle className="w-5 h-5 text-red-600" />
          </div>
          <div className="flex-1">
            <div className="bg-red-50 border border-red-200 rounded-lg p-3">
              <p className="text-red-800">{message.content}</p>
            </div>
            <p className="text-xs text-gray-500 mt-2">
              {formatTimestamp(message.timestamp)}
            </p>
          </div>
        </div>
      )
    }

    if (message.type === 'user') {
      return (
        <div className="flex items-start space-x-3">
          <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
            <User className="w-5 h-5 text-blue-600" />
          </div>
          <div className="flex-1">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
              <p className="text-gray-900 whitespace-pre-wrap">{message.content}</p>
            </div>
            <p className="text-xs text-gray-500 mt-2">
              {formatTimestamp(message.timestamp)}
            </p>
          </div>
        </div>
      )
    }

    if (message.type === 'ai') {
      return (
        <div className="flex items-start space-x-3">
          <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center flex-shrink-0">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div className="flex-1">
            <div className="bg-white border border-gray-200 rounded-lg p-3">
              <p className="text-gray-900 whitespace-pre-wrap">{message.content}</p>
              
              {/* Sources */}
              {message.sources && message.sources.length > 0 && (
                <div className="mt-4">
                  <button
                    onClick={() => setShowSources(!showSources)}
                    className="flex items-center space-x-2 text-sm text-blue-600 hover:text-blue-800 transition-colors"
                  >
                    {showSources ? (
                      <ChevronUp className="w-4 h-4" />
                    ) : (
                      <ChevronDown className="w-4 h-4" />
                    )}
                    <span>
                      {message.chunksUsed} nguồn tham khảo
                    </span>
                  </button>
                  
                  {showSources && (
                    <div className="mt-3 space-y-2">
                      {message.sources.map((source, index) => (
                        <div key={index} className="bg-gray-50 rounded-lg p-3">
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center space-x-2">
                              <FileText className="w-4 h-4 text-gray-500" />
                              <span className="text-sm font-medium text-gray-700">
                                {source.metadata?.filename || 'Unknown'}
                              </span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <span className="text-xs text-gray-500">
                                Similarity: {(source.similarity * 100).toFixed(1)}%
                              </span>
                              <button
                                onClick={() => setExpandedSource(expandedSource === index ? null : index)}
                                className="text-blue-600 hover:text-blue-800"
                              >
                                {expandedSource === index ? (
                                  <ChevronUp className="w-4 h-4" />
                                ) : (
                                  <ChevronDown className="w-4 h-4" />
                                )}
                              </button>
                            </div>
                          </div>
                          
                          {expandedSource === index && (
                            <div className="mt-2">
                              <p className="text-sm text-gray-600 bg-white p-2 rounded border">
                                {source.chunk}
                              </p>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
            
            <div className="flex items-center justify-between mt-2">
              <p className="text-xs text-gray-500">
                {formatTimestamp(message.timestamp)}
              </p>
              
              <div className="flex items-center space-x-3">
                {message.chunksUsed > 0 && (
                  <span className="text-xs text-gray-500">
                    Sử dụng {message.chunksUsed} chunks
                  </span>
                )}
                
                {/* Hiển thị thông tin về processing method và model */}
                {message.metadata && (
                  <div className="flex items-center space-x-2">
                    {message.metadata.processing_method && (
                      <span className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded-full">
                        {message.metadata.processing_method === 'azure_openai_chat' ? '🤖 Azure OpenAI' : 
                         message.metadata.processing_method === 'fallback' ? '⚠️ Fallback' :
                         message.metadata.processing_method === 'document_summary' ? '📝 Summary' :
                         message.metadata.processing_method === 'file_list' ? '📚 File List' :
                         message.metadata.processing_method}
                      </span>
                    )}
                    
                    {message.metadata.model_used && message.metadata.model_used !== 'unknown' && (
                      <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded-full">
                        {message.metadata.model_used}
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )
    }

    return null
  }

  return (
    <div className="animate-fade-in">
      {renderMessageContent()}
    </div>
  )
}

export default ChatMessage
