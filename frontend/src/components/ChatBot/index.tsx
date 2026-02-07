import React, { useState, useRef, useEffect } from 'react';
import { marked } from 'marked';

const API_URL = process.env.NODE_ENV === 'development'
  ? 'http://localhost:8000'
  : 'https://hackathon-textbook-api.vercel.app';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

export default function ChatBot(): React.ReactElement {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Hi! I\'m your textbook assistant. Ask me anything about Physical AI & Humanoid Robotics. You can also **select text** on the page first, then ask a question about it.' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedText, setSelectedText] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Capture text selection from the page (outside chatbot)
  useEffect(() => {
    const handleMouseUp = (e: MouseEvent) => {
      // Ignore selections inside the chatbot panel
      if (panelRef.current?.contains(e.target as Node)) return;

      const selection = window.getSelection();
      const text = selection ? selection.toString().trim() : '';
      if (text.length > 0) {
        setSelectedText(text.length > 500 ? text.slice(0, 500) + '...' : text);
      }
    };

    document.addEventListener('mouseup', handleMouseUp);
    return () => document.removeEventListener('mouseup', handleMouseUp);
  }, []);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    const contextText = selectedText;
    const userMessage: Message = {
      role: 'user',
      content: contextText
        ? `[Selected: "${contextText.slice(0, 100)}${contextText.length > 100 ? '...' : ''}"]\n\n${trimmed}`
        : trimmed,
    };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setSelectedText('');
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/v1/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: trimmed,
          selected_text: contextText,
        }),
      });

      if (!response.ok) throw new Error('Chat request failed');

      const data = await response.json();
      setMessages(prev => [...prev, { role: 'assistant', content: data.response }]);
    } catch {
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: 'Sorry, I encountered an error. Please make sure the backend is running.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <>
      <button
        className="chatbot-fab"
        onClick={() => setIsOpen(!isOpen)}
        aria-label={isOpen ? 'Close chat' : 'Open chat'}
      >
        {isOpen ? '\u2715' : '\uD83D\uDCAC'}
      </button>

      {isOpen && (
        <div className="chatbot-panel" ref={panelRef}>
          <div className="chatbot-header">
            <span>Textbook Assistant</span>
            <span style={{ fontSize: 12, opacity: 0.8 }}>RAG-powered</span>
          </div>

          <div className="chatbot-messages">
            {messages.map((msg, i) => (
              <div
                key={i}
                className={`chatbot-message ${msg.role}`}
                dangerouslySetInnerHTML={{ __html: marked.parse(msg.content) as string }}
              />
            ))}
            {loading && (
              <div className="chatbot-message assistant">
                Thinking...
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {selectedText && (
            <div className="chatbot-selected-text">
              <span className="chatbot-selected-label">Selected text:</span>
              <span className="chatbot-selected-preview">
                {selectedText.slice(0, 80)}{selectedText.length > 80 ? '...' : ''}
              </span>
              <button
                className="chatbot-selected-clear"
                onClick={() => setSelectedText('')}
                aria-label="Clear selection"
              >
                &times;
              </button>
            </div>
          )}

          <div className="chatbot-input-area">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={selectedText ? 'Ask about the selected text...' : 'Ask about the textbook...'}
              disabled={loading}
            />
            <button onClick={sendMessage} disabled={loading}>
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
}
