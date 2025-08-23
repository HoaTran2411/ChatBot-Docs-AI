import React, { useState, useRef, useEffect } from 'react'
import { Send, Paperclip, Trash2, Bot, User, AlertCircle } from 'lucide-react'
import { useChat } from '../contexts/ChatContext'
import ChatMessage from '../components/ChatMessage'

const ChatPage = () => {
  const [inputMessage, setInputMessage] = useState('')
  const [selectedFile, setSelectedFile] = useState(null)
  const fileInputRef = useRef(null)
  const messagesEndRef = useRef(null)
  
  const { 
    messages, 
    isLoading, 
    error, 
    sendMessage, 
    clearChat,
    documents 
  } = useChat()

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    console.log('🔍 handleSubmit called')
    console.log('📝 inputMessage:', inputMessage)
    console.log('📝 inputMessage.trim():', inputMessage.trim())
    console.log('⏳ isLoading:', isLoading)
    
    if (!inputMessage.trim() || isLoading) {
      console.log('❌ Submit blocked - empty message or loading')
      return
    }

    const message = inputMessage.trim()
    console.log('📤 Sending message:', message)
    setInputMessage('')
    
    // Send message to RAG system
    await sendMessage(message)
  }

  const handleFileSelect = (e) => {
    const file = e.target.files[0]
    if (file) {
      setSelectedFile(file)
      // You could also upload the file here if needed
    }
  }

  const handleClearChat = () => {
    if (window.confirm('Bạn có chắc muốn xóa toàn bộ lịch sử chat?')) {
      clearChat()
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  // Check if send button should be enabled
  const isSendButtonEnabled = inputMessage.trim() && !isLoading

  return (
    <div className="flex flex-col h-full bg-white">
      {/* Chat Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">AI Chatbot RAG</h2>
          <p className="text-sm text-gray-500">
            Hỏi đáp về tài liệu của bạn
          </p>
        </div>
        
        <div className="flex items-center space-x-2">
          {documents.length > 0 && (
            <span className="text-sm text-gray-500">
              {documents.length} tài liệu đã upload
            </span>
          )}
          
          <button
            onClick={handleClearChat}
            className="p-2 text-gray-400 hover:text-red-500 transition-colors"
            title="Xóa lịch sử chat"
          >
            <Trash2 className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          // Welcome message
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <Bot className="w-8 h-8 text-white" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Chào mừng đến với AI Chatbot RAG!
            </h3>
            <p className="text-gray-600 mb-6 max-w-md mx-auto">
              Tôi có thể giúp bạn tìm kiếm, tóm tắt và trả lời câu hỏi về tài liệu của bạn.
            </p>
            
            {documents.length === 0 ? (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-md mx-auto">
                <p className="text-blue-800 text-sm">
                  💡 <strong>Bước đầu tiên:</strong> Upload tài liệu (PDF/TXT) để bắt đầu sử dụng RAG system.
                </p>
              </div>
            ) : (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4 max-w-md mx-auto">
                <p className="text-green-800 text-sm">
                  ✅ <strong>Sẵn sàng:</strong> Bạn đã có {documents.length} tài liệu. Hãy đặt câu hỏi!
                </p>
              </div>
            )}
            
            <div className="mt-6 space-y-2">
              <p className="text-sm text-gray-500">Ví dụ câu hỏi:</p>
              <div className="flex flex-wrap justify-center gap-2">
                {[
                  "Tóm tắt tài liệu",
                  "Giải thích về RAG",
                  "Các công nghệ sử dụng",
                  "Ưu điểm của hệ thống"
                ].map((example, index) => (
                  <button
                    key={index}
                    onClick={() => setInputMessage(example)}
                    className="px-3 py-1 bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm rounded-full transition-colors"
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          // Chat messages
          messages.map((message) => (
            <ChatMessage key={message.id} message={message} />
          ))
        )}
        
        {/* Loading indicator */}
        {isLoading && (
          <div className="flex items-center space-x-2 text-gray-500">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
            <span>AI đang suy nghĩ...</span>
          </div>
        )}
        
        {/* Error message */}
        {error && (
          <div className="flex items-center space-x-2 text-red-500 bg-red-50 p-3 rounded-lg">
            <AlertCircle className="w-5 h-5" />
            <span>{error}</span>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <div className="border-t border-gray-200 p-4">
        <form onSubmit={handleSubmit} className="flex items-end space-x-3">
          {/* File attachment */}
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
            title="Đính kèm file"
          >
            <Paperclip className="w-5 h-5" />
          </button>
          
          <input
            ref={fileInputRef}
            type="file"
            accept=".txt,.pdf"
            onChange={handleFileSelect}
            className="hidden"
          />
          
          {/* Message input */}
          <div className="flex-1">
            <textarea
              value={inputMessage}
              onChange={(e) => {
                console.log('📝 Input changed:', e.target.value)
                setInputMessage(e.target.value)
              }}
              onKeyPress={handleKeyPress}
              placeholder="Nhập câu hỏi của bạn..."
              className="w-full p-3 border border-gray-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows="1"
              style={{ minHeight: '44px', maxHeight: '120px' }}
            />
          </div>
          
          {/* Send button */}
          <button
            type="submit"
            disabled={!isSendButtonEnabled}
            className={`p-3 rounded-lg transition-colors ${
              isSendButtonEnabled 
                ? 'bg-blue-600 text-white hover:bg-blue-700' 
                : 'bg-gray-300 text-gray-500 cursor-not-allowed'
            }`}
            title={isSendButtonEnabled ? "Gửi tin nhắn" : "Nhập tin nhắn để gửi"}
            onClick={() => {
              console.log('🔘 Send button clicked')
              console.log('📝 inputMessage:', inputMessage)
              console.log('📝 inputMessage.trim():', inputMessage.trim())
              console.log('⏳ isLoading:', isLoading)
              console.log('✅ isSendButtonEnabled:', isSendButtonEnabled)
            }}
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
        
        {/* Selected file info */}
        {selectedFile && (
          <div className="mt-2 flex items-center space-x-2 text-sm text-gray-600">
            <Paperclip className="w-4 h-4" />
            <span>{selectedFile.name}</span>
            <button
              onClick={() => setSelectedFile(null)}
              className="text-red-500 hover:text-red-700"
            >
              ×
            </button>
          </div>
        )}
        
        {/* Help text */}
        <p className="text-xs text-gray-500 mt-2 text-center">
          Nhấn Enter để gửi, Shift+Enter để xuống dòng
        </p>
        
        {/* Debug info */}
        {/* <div className="text-xs text-gray-400 p-2 bg-gray-50 rounded mt-2">
          Debug: isLoading={isLoading.toString()}, inputMessage="{inputMessage}", isSendButtonEnabled={isSendButtonEnabled.toString()}, hasError={error ? 'true' : 'false'}
        </div> */}
      </div>
    </div>
  )
}

export default ChatPage
