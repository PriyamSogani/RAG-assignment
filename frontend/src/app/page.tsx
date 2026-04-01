"use client";

import { useState } from "react";
import FileUpload from "@/components/FileUpload";
import ChatBox from "@/components/ChatBox";

export default function Home() {
  const [docsReady, setDocsReady] = useState(false);

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-[380px] flex-shrink-0 border-r border-white/10 bg-white/[0.01] flex flex-col">
        {/* logo */}
        <div className="p-6 border-b border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-600 to-fuchsia-600 flex items-center justify-center shadow-lg shadow-violet-600/25">
              <img src="/chatbot.png" alt="Logo" className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-gray-100 tracking-tight">RAG ChatBot</h1>
              <p className="text-xs text-gray-500">AI-Powered Document Search</p>
            </div>
          </div>
        </div>

        {/* Upload section */}
        <div className="p-5 flex-1 overflow-y-auto">
          <div className="mb-4">
            <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1">
              Documents
            </h2>
            <p className="text-xs text-gray-600">
              First Upload your PDFs to build your pre-context knowledge base.
            </p>
          </div>
          <FileUpload onUploadComplete={() => setDocsReady(true)} />

          {/* Status indicator */}
          <div className="mt-6 p-4 rounded-xl bg-white/[0.03] border border-white/10">
            <div className="flex items-center gap-2 mb-2">
              <div className={`w-2 h-2 rounded-full ${docsReady ? "bg-emerald-400 shadow-lg shadow-emerald-500/50" : "bg-gray-600"}`} />
              <span className="text-xs font-medium text-gray-400">
                {docsReady ? "Knowledge base ready" : "No documents loaded"}
              </span>
            </div>
            <p className="text-xs text-gray-600">
              {docsReady
                ? "You can now ask questions about your documents in the chat."
                : "Upload PDF documents to get started."}
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-white/10">
          <p className="text-[10px] text-gray-600 text-center">
            Built with Next.js · FastAPI · LangChain · FAISS  
          </p>
        </div>
      </aside>

      {/*Main chat area */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="flex-shrink-0 border-b border-white/10 bg-white/[0.02] backdrop-blur-sm px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-gray-200">ChatBot</h2>
              <p className="text-xs text-gray-500">Ask questions about your uploaded documents</p>
            </div>
            <div className="flex items-center gap-2 text-xs text-gray-500">
              <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              Online
            </div>
          </div>
        </header>

        {/* Chatbox */}
        <div className="flex-1 min-h-0">
          <ChatBox />
        </div>
      </main>
    </div>
  );
}
