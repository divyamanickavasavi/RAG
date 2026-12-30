
import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'
const STORAGE_KEY = 'rag_chat_conversations'

function createChat(documentId = '', filename = '') {
  return {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    title: 'New Chat',
    documentId,
    filename,
    messages: []
  }
}

function App() {
  const [file, setFile] = useState(null)

  // Load previous conversations from localStorage
  const [conversations, setConversations] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
    } catch {
      return []
    }
  })

  const [activeChatId, setActiveChatId] = useState(() => {
    return localStorage.getItem('rag_active_chat') || ''
  })

  const [status, setStatus] = useState('')
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)

  const activeChat = conversations.find(
    chat => chat.id === activeChatId
  )

  const messages = activeChat?.messages || []
  const documentId = activeChat?.documentId || ''
  const filename = activeChat?.filename || ''

  // Save conversations whenever they change
  useEffect(() => {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(conversations)
    )
  }, [conversations])

  // Save currently selected conversation
  useEffect(() => {
    if (activeChatId) {
      localStorage.setItem('rag_active_chat', activeChatId)
    }
  }, [activeChatId])

  // Create first conversation if none exists
  useEffect(() => {
    if (conversations.length === 0) {
      const chat = createChat()
      setConversations([chat])
      setActiveChatId(chat.id)
    } else if (!conversations.some(chat => chat.id === activeChatId)) {
      setActiveChatId(conversations[0].id)
    }
  }, [conversations.length, activeChatId])

  const updateChat = (chatId, callback) => {
    setConversations(prev =>
      prev.map(chat =>
        chat.id === chatId ? callback(chat) : chat
      )
    )
  }

  const addMessage = (chatId, message) => {
    updateChat(chatId, chat => ({
      ...chat,
      messages: [...chat.messages, message],
      title:
        chat.title === 'New Chat' && message.role === 'user'
          ? message.text.slice(0, 30) +
            (message.text.length > 30 ? '...' : '')
          : chat.title
    }))
  }

  // Start a new conversation
  const newChat = () => {
    const chat = createChat(documentId, filename)

    setConversations(prev => [chat, ...prev])
    setActiveChatId(chat.id)
    setQuestion('')
    setStatus('')
  }

  // Select an existing conversation
  const selectChat = (chat) => {
    setActiveChatId(chat.id)
    setQuestion('')
    setStatus(
      chat.documentId ? 'Previous document selected.' : ''
    )
    setFile(null)
  }

  // Upload PDF
  const uploadPDF = async () => {
    if (!file) {
      alert('Please select a PDF first.')
      return
    }

    setLoading(true)
    setStatus('Uploading...')

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData
      })

      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Upload failed')

      // New PDF gets its own conversation
      const chat = createChat(data.document_id, data.filename)

      setConversations(prev => [chat, ...prev])
      setActiveChatId(chat.id)

      setStatus('Uploaded successfully. Ready to process.')
      setFile(null)

    } catch (error) {
      setStatus(error.message)
    } finally {
      setLoading(false)
    }
  }

  // Process selected document
  const processDocument = async () => {
    if (!documentId) {
      alert('Please upload a PDF first.')
      return
    }

    setLoading(true)
    setStatus('Processing document...')

    try {
      const response = await fetch(
        `${API_URL}/process/${documentId}`,
        { method: 'POST' }
      )

      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Processing failed')

      setStatus('Document processed successfully!')

    } catch (error) {
      setStatus(error.message)
    } finally {
      setLoading(false)
    }
  }

  // Send question
  const sendMessage = async (event) => {
    event.preventDefault()

    if (!question.trim() || !documentId || loading) return

    const userQuestion = question.trim()
    const currentChatId = activeChatId
    const currentDocumentId = documentId

    addMessage(currentChatId, {
      role: 'user',
      text: userQuestion
    })

    setQuestion('')
    setLoading(true)

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          document_id: currentDocumentId,
          question: userQuestion
        })
      })

      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Chat failed')

      addMessage(currentChatId, {
        role: 'assistant',
        text: data.answer,
        sources: data.sources || []
      })

    } catch (error) {
      addMessage(currentChatId, {
        role: 'assistant',
        text: `Error: ${error.message}`
      })
    } finally {
      setLoading(false)
    }
  }

  // Clear only current conversation
  const clearChat = () => {
    if (!activeChatId) return

    updateChat(activeChatId, chat => ({
      ...chat,
      messages: [],
      title: 'New Chat'
    }))
  }
  // Delete a conversation from history
  const deleteChat = (chatId) => {
    const confirmDelete = window.confirm(
      'Are you sure you want to delete this conversation?'
    )
    if (!confirmDelete) return
    const updatedConversations = conversations.filter(
      chat => chat.id !== chatId
    )
    if (chatId === activeChatId) {
      const chat = createChat()
      setConversations([chat, ...updatedConversations])
      setActiveChatId(chat.id)
    } else {
      setConversations(updatedConversations)
    }
  }

  return (
    <div className="app">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">✦</div>
          <h2>RAG Assistant</h2>
        </div>

        <button className="new-chat-btn" onClick={newChat}>
          + New Chat
        </button>

        <div className="sidebar-section">
          <h3>DOCUMENT</h3>

          <div className="document-info">
            <span className="document-icon">📄</span>
            <div>
              <strong>{filename || 'No document selected'}</strong>
              <small>
                {documentId ? 'Document uploaded' : 'Upload a PDF to begin'}
              </small>
            </div>
          </div>
        </div>

        <div className="sidebar-section">
          <h3>CHAT HISTORY</h3>
          
          
        <div className="history-list">
          {conversations
          .map(chat => (
          <div
          key={chat.id}
          className={`history-item ${
            chat.id === activeChatId ? 'active' : ''
          }`}
          >
            <button onClick={() => selectChat(chat)}>
              💬 {chat.title}
              </button>
              
              <button
              className="delete-chat-btn"
              onClick={() => deleteChat(chat.id)}
              title="Delete chat"
              >
                🗑
                </button>
          </div>
              ))}
        </div>
        </div>

        <div className="sidebar-bottom">
          <div className="ai-status">
            <span className="online-dot"></span>
            AI Assistant
            <small>Powered by RAG</small>
          </div>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="header">
          <div>
            <h1>Document Intelligence</h1>
            <p>Chat with your documents using AI.</p>
          </div>

          <div className="header-status">
            <span className="online-dot"></span>
            {documentId ? 'Document selected' : 'Waiting for document'}
          </div>
        </header>

        <div className="container">

          {/* UPLOAD SECTION */}
          <section className="upload-card">

            <div className="section-heading">
              <div>
                <h2>Upload your document</h2>
                <p>Upload a PDF and let AI understand its content.</p>
              </div>
              <span className="upload-symbol">↥</span>
            </div>

            <label className="upload-area">
              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={event => {
                  setFile(event.target.files[0] || null)
                  setStatus('')
                }}
              />

              <span className="upload-icon">📁</span>
              <strong>
                {file ? file.name : 'Choose your PDF document'}
              </strong>
              <small>Click here to browse PDF files</small>
            </label>

            <div className="upload-actions">

              <button
                className="upload-btn"
                onClick={uploadPDF}
                disabled={loading || !file}
              >
                Upload PDF
              </button>

              <button
                className="process-btn"
                onClick={processDocument}
                disabled={loading || !documentId}
              >
                Process Document →
              </button>

            </div>

            {filename && (
              <p className="selected-file">
                Selected: {filename}
              </p>
            )}

            {status && <p className="status">{status}</p>}

          </section>

          {/* CHAT SECTION */}
          <section className="chat-card">

            <div className="chat-header">
              <div>
                <h2>Chat with your PDF</h2>
                <p>Ask questions and get document-based answers.</p>
              </div>

              <button
                className="clear-btn"
                onClick={clearChat}
                disabled={messages.length === 0}
              >
                Clear Chat
              </button>
            </div>

            <div className="messages">

              {messages.length === 0 && (
                <div className="empty">
                  <div className="empty-icon">✧</div>
                  <h3>How can I help you today?</h3>
                  <p>
                    Upload and process a PDF to start asking
                    questions about your document.
                  </p>
                </div>
              )}

              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`message ${message.role}`}
                >
                  <strong>
                    {message.role === 'user'
                      ? 'You'
                      : '✦ AI Assistant'}
                  </strong>

                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.text}
                  </ReactMarkdown>

                  {message.sources?.length > 0 && (
                    <div className="sources">
                      <strong>📚 Sources</strong>

                      {message.sources.map((source, i) => (
                        <span key={i}>
                          {source.document} — Page {source.page}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}

              {loading && (
                <div className="message assistant">
                  <strong>✦ AI Assistant</strong>
                  <p>Thinking...</p>
                </div>
              )}

            </div>

            <form onSubmit={sendMessage} className="chat-input">

              <input
                type="text"
                value={question}
                onChange={event => setQuestion(event.target.value)}
                placeholder="Ask anything about your PDF..."
                disabled={loading || !documentId}
              />

              <button
                type="submit"
                disabled={loading || !documentId || !question.trim()}
              >
                {loading ? '...' : 'Send ➤'}
              </button>

            </form>

            <p className="chat-footer">
              AI responses are generated using your uploaded document.
            </p>

          </section>

        </div>
      </main>

    </div>
  )
}

export default App
