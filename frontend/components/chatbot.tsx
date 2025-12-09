// components/ChatBot.tsx
"use client";

import { useState, useEffect, useRef } from "react";
import { Send, Trash2, X, Maximize2, Minimize2 } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
  intent?: string;
}

interface Props {
  isOpen: boolean;
  onClose: () => void;
}

export default function ChatBot({ isOpen, onClose }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [isMaximized, setIsMaximized] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const saved = localStorage.getItem("chatHistory");
    if (saved) {
      try {
        setMessages(JSON.parse(saved));
      } catch (error) {
        console.error("Error loading chat history:", error);
      }
    }
  }, []);

  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem("chatHistory", JSON.stringify(messages));
    }
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = { role: "user", content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch("http://localhost:8080/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: input,
          conversation_history: messages.map((m) => ({
            role: m.role,
            content: m.content,
          })),
        }),
      });

      const data = await response.json();
      const assistantMessage: Message = {
        role: "assistant",
        content: data.response,
        intent: data.intent,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error("Error:", error);
      const errorMessage: Message = {
        role: "assistant",
        content: "Sorry, something went wrong. Please try again.",
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = () => {
    if (confirm("Clear chat history?")) {
      setMessages([]);
      localStorage.removeItem("chatHistory");
    }
  };

  const toggleMaximize = () => {
    setIsMaximized(!isMaximized);
  };

  if (!isOpen) return null;

  return (
    <div
      className={`fixed bg-white shadow-2xl z-40 flex flex-col overflow-hidden border border-gray-200 transition-all duration-300 ${
        isMaximized
          ? "top-15 left-10 right-10 bottom-15 rounded-xl"
          : "bottom-24 right-6 w-96 h-[600px] rounded-2xl"
      }`}
    >
      {/* Header - Fixed with proper flex */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 px-4 py-3 text-white flex items-center justify-between shrink-0">
        <div className="flex-1 min-w-0 mr-3">
          <h2 className="text-lg font-bold leading-tight">AI Support</h2>
          <p className="text-xs text-blue-100 leading-tight">
            {messages.length} messages
          </p>
        </div>
        <div className="flex items-center gap-1 shrink-0">
          <button
            onClick={toggleMaximize}
            className="hover:bg-white/20 p-2 rounded-lg transition"
            title={isMaximized ? "Minimize" : "Maximize"}
          >
            {isMaximized ? (
              <Minimize2 className="w-4 h-4" />
            ) : (
              <Maximize2 className="w-4 h-4" />
            )}
          </button>
          <button
            onClick={onClose}
            className="hover:bg-white/20 p-2 rounded-lg transition"
            title="Close"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full mx-auto mb-4 flex items-center justify-center">
              <span className="text-3xl">👋</span>
            </div>
            <p className="text-gray-600 text-sm">How can I help you today?</p>
            <div className="mt-4 space-y-2">
              <button
                onClick={() => setInput("What wireless products do you have?")}
                className="block w-full text-left px-4 py-2 bg-white rounded-lg hover:bg-gray-50 text-sm text-gray-700 border border-gray-200"
              >
                🔍 Browse wireless products
              </button>
              <button
                onClick={() => setInput("Show me keyboards")}
                className="block w-full text-left px-4 py-2 bg-white rounded-lg hover:bg-gray-50 text-sm text-gray-700 border border-gray-200"
              >
                ⌨️ Show me keyboards
              </button>
              <button
                onClick={() => setInput("Track my order ORD001")}
                className="block w-full text-left px-4 py-2 bg-white rounded-lg hover:bg-gray-50 text-sm text-gray-700 border border-gray-200"
              >
                📦 Track my order
              </button>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`${
                isMaximized ? "max-w-[70%]" : "max-w-[80%]"
              } rounded-2xl p-3 ${
                message.role === "user"
                  ? "bg-gradient-to-r from-blue-600 to-purple-600 text-white"
                  : "bg-white border border-gray-200 text-gray-800"
              }`}
            >
              <p className="text-sm whitespace-pre-line">{message.content}</p>
              {message.intent && (
                <span className="text-xs opacity-70 mt-1 block">
                  {message.intent.replace("_", " ")}
                </span>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-2xl p-3">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-purple-600 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input - Fixed at bottom */}
      <div className="border-t border-gray-200 p-4 bg-white shrink-0">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) =>
              e.key === "Enter" && !e.shiftKey && sendMessage()
            }
            placeholder="Type your message..."
            className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
            disabled={loading}
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="bg-gradient-to-r from-blue-600 to-purple-600 text-white p-2 rounded-lg hover:opacity-90 disabled:opacity-50 transition shrink-0"
            title="Send message"
          >
            <Send className="w-5 h-5" />
          </button>
          {messages.length > 0 && (
            <button
              onClick={clearHistory}
              className="text-gray-500 hover:text-red-600 p-2 rounded-lg hover:bg-gray-100 transition shrink-0"
              title="Clear history"
            >
              <Trash2 className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
