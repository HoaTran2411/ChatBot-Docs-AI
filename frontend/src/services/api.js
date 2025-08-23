import axios from 'axios'

const API_BASE_URL = '/api'

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth headers here if needed
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.detail || error.response.data?.message || 'Lỗi server'
      return Promise.reject(new Error(message))
    } else if (error.request) {
      // Request made but no response
      return Promise.reject(new Error('Không thể kết nối đến server'))
    } else {
      // Something else happened
      return Promise.reject(new Error('Lỗi không xác định'))
    }
  }
)

// Chat API
export const chatAPI = {
  // Legacy methods for backward compatibility
  sendMessage: async (message, docId = null) => {
    return api.post('/chat', {
      message,
      doc_id: docId,
      top_k: 5
    })
  },

  getChatHistory: async (limit = 50) => {
    return api.get(`/chat/history?limit=${limit}`)
  },

  clearChatHistory: async () => {
    return api.delete('/chat/history')
  },

  getChatStats: async () => {
    return api.get('/chat/stats')
  },

  summarizeDocument: async (docId) => {
    return api.post('/chat/summarize', { doc_id: docId })
  },

  searchDocuments: async (query, topK = 5) => {
    return api.post('/chat/search', { query, top_k: topK })
  },

  // New session-based methods
  createSession: async (userId, title = null) => {
    return api.post('/chat/sessions', {
      user_id: userId,
      title: title
    })
  },

  getUserSessions: async (userId) => {
    return api.get(`/chat/sessions/${userId}`)
  },

  sendMessageWithSession: async (sessionId, userId, message, includeHistory = true, historyLimit = 10) => {
    return api.post(`/chat/sessions/${sessionId}/message`, {
      session_id: sessionId,
      user_id: userId,
      message: message,
      include_history: includeHistory,
      history_limit: historyLimit
    })
  },

  getSessionHistory: async (sessionId, userId, limit = 20) => {
    return api.get(`/chat/sessions/${sessionId}/history?user_id=${userId}&limit=${limit}`)
  },

  getSessionSummary: async (sessionId, userId) => {
    return api.post(`/chat/sessions/${sessionId}/summary`, {
      session_id: sessionId,
      user_id: userId
    })
  },

  deleteSession: async (sessionId, userId) => {
    return api.delete(`/chat/sessions/${sessionId}?user_id=${userId}`)
  }
}

// Documents API
export const documentsAPI = {
  // Upload document
  uploadDocument: async (file, description = '') => {
    const formData = new FormData()
    formData.append('file', file)
    if (description) {
      formData.append('description', description)
    }

    return api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  // Get all documents
  getDocuments: async () => {
    return api.get('/documents')
  },

  // Get specific document
  getDocument: async (filename) => {
    return api.get(`/documents/${filename}`)
  },

  // Download document
  downloadDocument: async (filename) => {
    return api.get(`/documents/${filename}/download`, {
      responseType: 'blob'
    })
  },

  // View document
  viewDocument: async (filename) => {
    const fileExt = filename.split('.').pop().toLowerCase()
    if (fileExt === 'pdf') {
      // PDF cần responseType blob
      return api.get(`/documents/${filename}/view`, {
        responseType: 'blob'
      })
    } else {
      // Text file cần responseType text
      return api.get(`/documents/${filename}/view`, {
        responseType: 'text'
      })
    }
  },

  // Delete document
  deleteDocument: async (filename) => {
    return api.delete(`/documents/${filename}`)
  },

  // Get documents stats
  getDocumentsStats: async () => {
    return api.get('/documents/stats')
  },

  // Reindex all documents
  reindexDocuments: async () => {
    return api.post('/documents/reindex')
  }
}

// Health check
export const healthAPI = {
  checkHealth: async () => {
    return api.get('/health')
  }
}

export default api
