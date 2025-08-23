import React, { createContext, useContext, useReducer, useEffect } from 'react'
import { chatAPI, documentsAPI } from '../services/api'

const ChatContext = createContext()

const initialState = {
  messages: [],
  isLoading: false,
  error: null,
  documents: [],
  currentDocument: null,
  // Session management
  currentSession: null,
  sessions: [],
  userId: 'default_user' // In production, this should come from auth
}

const chatReducer = (state, action) => {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, isLoading: action.payload }
    
    case 'SET_ERROR':
      return { ...state, error: action.payload, isLoading: false }
    
    case 'ADD_MESSAGE':
      return { 
        ...state, 
        messages: [...state.messages, action.payload],
        error: null 
      }
    
    case 'SET_MESSAGES':
      return { ...state, messages: action.payload }
    
    case 'CLEAR_MESSAGES':
      return { ...state, messages: [] }
    
    case 'SET_DOCUMENTS':
      return { ...state, documents: action.payload }
    
    case 'SET_CURRENT_DOCUMENT':
      return { ...state, currentDocument: action.payload }
    
    case 'ADD_DOCUMENT':
      return { 
        ...state, 
        documents: [...state.documents, action.payload] 
      }
    
    case 'REMOVE_DOCUMENT':
      return { 
        ...state, 
        documents: state.documents.filter(doc => doc.filename !== action.payload) 
      }
    
    case 'SET_CURRENT_SESSION':
      return { ...state, currentSession: action.payload }
    
    case 'SET_SESSIONS':
      return { ...state, sessions: action.payload }
    
    case 'ADD_SESSION':
      return { 
        ...state, 
        sessions: [action.payload, ...state.sessions] 
      }
    
    case 'REMOVE_SESSION':
      return { 
        ...state, 
        sessions: state.sessions.filter(session => session.id !== action.payload) 
      }
    
    default:
      return state
  }
}

export const ChatProvider = ({ children }) => {
  const [state, dispatch] = useReducer(chatReducer, initialState)

  // Load data on mount
  useEffect(() => {
    console.log('🔄 ChatContext mounted, loading data...')
    loadSessions()
    loadDocuments()
  }, [])

  const loadSessions = async () => {
    try {
      dispatch({ type: 'SET_LOADING', payload: true })
      const response = await chatAPI.getUserSessions(state.userId)
      dispatch({ type: 'SET_SESSIONS', payload: response.sessions })
      
      // Auto-select the most recent session
      if (response.sessions.length > 0) {
        dispatch({ type: 'SET_CURRENT_SESSION', payload: response.sessions[0] })
        await loadSessionHistory(response.sessions[0].id)
      }
    } catch (error) {
      console.error('Error loading sessions:', error)
      // Create a new session if none exist
      await createNewSession()
    } finally {
      dispatch({ type: 'SET_LOADING', payload: false })
    }
  }

  const createNewSession = async () => {
    try {
      const session = await chatAPI.createSession(state.userId, 'New Chat Session')
      dispatch({ type: 'ADD_SESSION', payload: session })
      dispatch({ type: 'SET_CURRENT_SESSION', payload: session })
      dispatch({ type: 'SET_MESSAGES', payload: [] })
    } catch (error) {
      console.error('Error creating new session:', error)
    }
  }

  const loadSessionHistory = async (sessionId) => {
    try {
      const response = await chatAPI.getSessionHistory(sessionId, state.userId)
      dispatch({ type: 'SET_MESSAGES', payload: response.messages })
    } catch (error) {
      console.error('Error loading session history:', error)
    }
  }

  const loadDocuments = async () => {
    try {
      const response = await documentsAPI.getDocuments()
      dispatch({ type: 'SET_DOCUMENTS', payload: response })
    } catch (error) {
      console.error('Error loading documents:', error)
    }
  }

  const sendMessage = async (message, docId = null) => {
    try {
      console.log('🚀 Sending message:', message)
      dispatch({ type: 'SET_LOADING', payload: true })
      dispatch({ type: 'SET_ERROR', payload: null })

      // Ensure we have a current session
      if (!state.currentSession) {
        await createNewSession()
      }

      // Add user message immediately
      const userMessage = {
        id: Date.now(),
        type: 'user',
        content: message,
        timestamp: new Date().toISOString()
      }
      dispatch({ type: 'ADD_MESSAGE', payload: userMessage })

      // Send to API with session context
      console.log('📤 Calling chatAPI.sendMessageWithSession...')
      const response = await chatAPI.sendMessageWithSession(
        state.currentSession.id,
        state.userId,
        message,
        true, // include history
        10    // history limit
      )
      console.log('✅ API response:', response)
      
      // Add AI response
      const aiMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: response.response,
        timestamp: new Date().toISOString(),
        sources: response.context_used || [],
        chunksUsed: response.metadata?.chunks_used || 0,
        historySummary: response.history_summary,
        metadata: response.metadata || {}  // Thêm metadata từ response
      }
      dispatch({ type: 'ADD_MESSAGE', payload: aiMessage })

    } catch (error) {
      console.error('❌ Error in sendMessage:', error)
      dispatch({ type: 'SET_ERROR', payload: error.message })
      
      // Add error message
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: `Lỗi: ${error.message}`,
        timestamp: new Date().toISOString()
      }
      dispatch({ type: 'ADD_MESSAGE', payload: errorMessage })
    } finally {
      dispatch({ type: 'SET_LOADING', payload: false })
    }
  }

  const clearChat = async () => {
    try {
      dispatch({ type: 'CLEAR_MESSAGES' })
      // Create a new session instead of clearing
      await createNewSession()
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: error.message })
    }
  }

  const switchSession = async (sessionId) => {
    try {
      const session = state.sessions.find(s => s.id === sessionId)
      if (session) {
        dispatch({ type: 'SET_CURRENT_SESSION', payload: session })
        await loadSessionHistory(sessionId)
      }
    } catch (error) {
      console.error('Error switching session:', error)
    }
  }

  const deleteSession = async (sessionId) => {
    try {
      await chatAPI.deleteSession(sessionId, state.userId)
      dispatch({ type: 'REMOVE_SESSION', payload: sessionId })
      
      // If we deleted the current session, create a new one
      if (state.currentSession && state.currentSession.id === sessionId) {
        await createNewSession()
      }
    } catch (error) {
      console.error('Error deleting session:', error)
    }
  }

  const getSessionSummary = async (sessionId) => {
    try {
      const response = await chatAPI.getSessionSummary(sessionId, state.userId)
      return response.summary
    } catch (error) {
      console.error('Error getting session summary:', error)
      return null
    }
  }

  const addDocument = (document) => {
    dispatch({ type: 'ADD_DOCUMENT', payload: document })
  }

  const removeDocument = (filename) => {
    dispatch({ type: 'REMOVE_DOCUMENT', payload: filename })
  }

  const setCurrentDocument = (document) => {
    dispatch({ type: 'SET_CURRENT_DOCUMENT', payload: document })
  }

  const value = {
    ...state,
    sendMessage,
    clearChat,
    addDocument,
    removeDocument,
    setCurrentDocument,
    loadDocuments,
    // Session management
    switchSession,
    deleteSession,
    getSessionSummary,
    createNewSession
  }

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  )
}

export const useChat = () => {
  const context = useContext(ChatContext)
  if (!context) {
    throw new Error('useChat must be used within a ChatProvider')
  }
  return context
}
