import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { Bot, Send, User, Compass, HelpCircle, BookOpen, AlertCircle } from 'lucide-react';

const Chatbot = () => {
  const { token } = useAuth();
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Initial greeting
  useEffect(() => {
    setMessages([
      {
        sender: 'bot',
        text: "Hello! I am your **AI Career Compass Coach**. Ask me anything about placement strategies, resume building, interview tips, or DSA preparation!"
      }
    ]);
  }, []);

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userQuery = query;
    setQuery('');
    setLoading(true);
    setError('');

    // 1. Add user query to conversation
    setMessages(prev => [...prev, { sender: 'user', text: userQuery }]);

    try {
      const response = await fetch('/api/chat/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ query: userQuery })
      });

      if (response.ok) {
        const data = await response.json();
        // data: { query, answer, source_documents }
        
        // 2. Add bot answer
        setMessages(prev => [...prev, {
          sender: 'bot',
          text: data.answer,
          sources: data.source_documents
        }]);
      } else {
        const err = await response.json();
        setError(err.detail || 'Chat query failed');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  const samplePrompts = [
    "How should I structure my final year project on my resume?",
    "What are the most commonly asked Python interview questions?",
    "How can I improve my placement readiness score?"
  ];

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white flex items-center gap-3">
          <Bot className="text-indigo-500" size={28} /> AI Career Coach Chat
        </h1>
        <p className="text-gray-400 text-sm mt-1">
          Ask questions and query our career guides repository via local Retrieval-Augmented Generation (RAG).
        </p>
      </div>

      {/* Main chat box */}
      <div className="glass-panel rounded-3xl border border-white/5 flex flex-col h-[550px] relative overflow-hidden shadow-2xl">
        
        {/* Messages body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {messages.map((m, idx) => {
            const isBot = m.sender === 'bot';
            return (
              <div key={idx} className={`flex gap-3.5 max-w-[85%] ${isBot ? 'mr-auto' : 'ml-auto flex-row-reverse'}`}>
                <div className={`w-8.5 h-8.5 rounded-full flex-shrink-0 flex items-center justify-center ${
                  isBot ? 'bg-indigo-600 text-white' : 'bg-purple-600 text-white'
                }`}>
                  {isBot ? <Bot size={18} /> : <User size={18} />}
                </div>

                <div className="space-y-3">
                  <div className={`p-4 rounded-2xl text-sm leading-relaxed ${
                    isBot 
                      ? 'bg-white/3 border border-white/5 text-gray-200 shadow-sm'
                      : 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/10'
                  }`}>
                    {/* Basic parsing for markdown-like bold highlights */}
                    {m.text.split('\n').map((line, lIdx) => (
                      <p key={lIdx} className={lIdx > 0 ? 'mt-1.5' : ''}>
                        {line.includes('**') ? (
                          line.split('**').map((part, pIdx) => 
                            pIdx % 2 === 1 ? <strong key={pIdx} className="text-indigo-300 font-bold">{part}</strong> : part
                          )
                        ) : line}
                      </p>
                    ))}
                  </div>

                  {/* Sources tag for RAG */}
                  {isBot && m.sources && m.sources.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 items-center pl-1">
                      <span className="text-[10px] text-gray-500 font-semibold uppercase tracking-wider flex items-center gap-1">
                        <BookOpen size={10} /> Sources:
                      </span>
                      {m.sources.map((src, sIdx) => (
                        <span key={sIdx} className="text-[9px] px-2 py-0.5 rounded bg-white/2 border border-white/5 text-gray-400 font-medium">
                          {src}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
          
          {loading && (
            <div className="flex gap-3.5 mr-auto">
              <div className="w-8.5 h-8.5 rounded-full bg-indigo-600 text-white flex items-center justify-center">
                <Bot size={18} />
              </div>
              <div className="flex items-center gap-1.5 px-4 py-3 bg-white/3 border border-white/5 rounded-2xl">
                <span className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce"></span>
                <span className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce [animation-delay:0.2s]"></span>
                <span className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce [animation-delay:0.4s]"></span>
              </div>
            </div>
          )}

          {error && (
            <div className="flex gap-2 items-center text-xs text-red-400 bg-red-500/10 border border-red-500/10 p-3 rounded-xl max-w-[85%] mx-auto">
              <AlertCircle size={14} />
              <span>{error}</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Quick suggestions block (if idle) */}
        {messages.length === 1 && (
          <div className="px-6 py-4 bg-white/1 border-t border-white/5">
            <span className="block text-[10px] font-bold uppercase tracking-wider text-gray-500 mb-2">Suggested Prompts</span>
            <div className="flex flex-col sm:flex-row gap-2.5">
              {samplePrompts.map((p, idx) => (
                <button
                  key={idx}
                  onClick={() => setQuery(p)}
                  className="px-3.5 py-2 text-left rounded-xl bg-white/2 hover:bg-white/4 border border-white/5 text-xs text-gray-400 hover:text-gray-200 transition-all cursor-pointer truncate"
                >
                  {p}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Input box */}
        <form onSubmit={handleQuery} className="p-4 border-t border-white/5 bg-white/1 flex gap-2">
          <input
            type="text"
            required
            disabled={loading}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type your placement queries here..."
            className="glass-input flex-1 px-4 py-3.5 rounded-xl text-sm disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-4.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl flex items-center justify-center transition-colors disabled:opacity-50 cursor-pointer shadow-lg shadow-indigo-600/10"
          >
            <Send size={16} />
          </button>
        </form>

      </div>
    </div>
  );
};

export default Chatbot;
