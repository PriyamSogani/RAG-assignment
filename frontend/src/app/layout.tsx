import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "RAG ChatBot — AI-Powered Document Search",
  description:
    "Upload PDF documents and ask questions. Get accurate answers grounded in your uploaded knowledge using Retrieval-Augmented Generation.",
  icons: {
    icon: "/chatbot.png",       // main favicon
    shortcut: "/chatbot.png",
    apple: "/chatbot.png",
  },
  };

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} antialiased`}>
        {/* Ambient background glow */}
        <div className="bg-glow" aria-hidden="true" />
        {children}
      </body>
    </html>
  );
}
