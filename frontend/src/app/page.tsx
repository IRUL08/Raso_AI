"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import {
  Image as ImageIcon,
  Send,
  Plus,
  Loader2,
  Menu,
  X,
  Sparkles,
  UtensilsCrossed,
  Leaf,
  ChefHat,
  MessageSquare,
  Sun,
  Moon,
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { NutritionPieChart } from "@/components/ui/nutrition-pie-chart";
import { useTheme } from "@/components/theme-provider";
import { RumahGadangBg } from "@/components/ui/rumah-gadang-bg";
import { MinangOrnament, MinangOrnamentSmall } from "@/components/ui/minang-ornament";

interface Message {
  role: "user" | "assistant";
  content: string;
  image?: string;
}

const SUGGESTIONS = [
  { icon: <UtensilsCrossed size={18} />, text: "Apa itu Rendang Padang?", subtitle: "Pelajari makanan ikonik" },
  { icon: <Leaf size={18} />, text: "Kandungan gizi Ayam Pop?", subtitle: "Analisis nutrisi lengkap" },
  { icon: <ChefHat size={18} />, text: "Bahan utama Gulai Tambusu?", subtitle: "Detail bahan dan bumbu" },
  { icon: <Sparkles size={18} />, text: "Makanan Padang paling bergizi?", subtitle: "Rekomendasi sehat" },
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const { theme, toggleTheme } = useTheme();

  const scrollRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedImage(file);
      setPreviewUrl(URL.createObjectURL(file));
    }
  };

  const clearImage = useCallback(() => {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setPreviewUrl(null);
    setSelectedImage(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }, [previewUrl]);

  const handleSend = async (overrideMessage?: string) => {
    const messageText = overrideMessage || input;
    if (!messageText.trim() && !selectedImage) return;

    const userMessage: Message = {
      role: "user",
      content: messageText || "Tolong jelaskan gambar ini.",
    };
    if (previewUrl) {
      userMessage.image = previewUrl;
    }

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      const chatHistory = messages.slice(-10).map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      let response;
      if (selectedImage) {
        const formData = new FormData();
        formData.append("file", selectedImage);
        formData.append("message", userMessage.content);
        formData.append("history", JSON.stringify(chatHistory));

        response = await fetch("http://localhost:8000/api/analyze-image", {
          method: "POST",
          body: formData,
        });
      } else {
        response = await fetch("http://localhost:8000/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ 
            message: userMessage.content, 
            history: chatHistory 
          }),
        });
      }

      if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        throw new Error(
          errorData?.detail || `Server error: ${response.status}`
        );
      }

      if (response.body) {
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");

        // Add empty assistant message
        setMessages((prev) => [...prev, { role: "assistant", content: "" }]);
        
        // Matikan loading saat stream sudah mulai agar UI tidak bertumpuk
        setIsLoading(false);

        let done = false;
        while (!done) {
          const { value, done: readerDone } = await reader.read();
          done = readerDone;
          if (value) {
            const chunk = decoder.decode(value, { stream: true });
            setMessages((prev) => {
              const updated = [...prev];
              const lastMsg = updated[updated.length - 1];
              // Immutable update - create new object instead of mutating
              updated[updated.length - 1] = {
                ...lastMsg,
                content: lastMsg.content + chunk,
              };
              return updated;
            });
          }
        }
      }
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : "Kesalahan tidak diketahui";
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `⚠️ **Maaf, terjadi kesalahan.**\n\n${errorMessage}\n\nPastikan backend server berjalan di \`http://localhost:8000\`.`,
        },
      ]);
    } finally {
      setIsLoading(false);
      clearImage();
    }
  };

  const isEmptyChat = messages.length === 0;

  return (
    <div
      className="flex h-screen overflow-hidden transition-colors duration-300"
      style={{ background: "var(--raso-bg-page)", color: "var(--raso-text-primary)" }}
    >
      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 backdrop-blur-sm z-40 md:hidden animate-fade-in"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed md:relative z-50 h-full w-[280px]
          backdrop-blur-2xl
          flex flex-col
          transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)]
          ${sidebarOpen ? "translate-x-0" : "-translate-x-full md:translate-x-0"}
        `}
        style={{
          background: "var(--raso-bg-sidebar)",
          borderRight: "1px solid var(--raso-border)",
        }}
      >
        {/* Sidebar Header */}
        <div className="p-4 pt-5">
          <Button
            variant="outline"
            className="w-full justify-start gap-2.5 transition-all duration-300 h-11 rounded-xl font-medium text-[13px]"
            style={{
              background: "var(--raso-accent-bg)",
              color: "var(--raso-accent)",
              borderColor: "var(--raso-accent-border)",
            }}
            onClick={() => {
              setMessages([]);
              setSidebarOpen(false);
            }}
          >
            <Plus size={16} strokeWidth={2.5} /> Chat Baru
          </Button>
        </div>

        {/* Sidebar Content */}
        <ScrollArea className="flex-1 px-3 py-1 min-h-0">
          <p
            className="text-[10px] font-semibold mb-2 mt-4 px-3 uppercase tracking-[0.12em]"
            style={{ color: "var(--raso-text-muted)" }}
          >
            Riwayat Terbaru
          </p>
          <div
            className="sidebar-item px-3 py-2.5 text-[13px] rounded-lg cursor-pointer truncate flex items-center gap-2.5"
            style={{ color: "var(--raso-text-secondary)" }}
          >
            <MessageSquare size={14} className="shrink-0 opacity-40" />
            <span className="truncate">🍛 Resep Rendang Daging</span>
          </div>
          <div
            className="sidebar-item px-3 py-2.5 text-[13px] rounded-lg cursor-pointer truncate flex items-center gap-2.5"
            style={{ color: "var(--raso-text-secondary)" }}
          >
            <MessageSquare size={14} className="shrink-0 opacity-40" />
            <span className="truncate">🍗 Nutrisi Ayam Pop</span>
          </div>
        </ScrollArea>

        {/* Sidebar Ornament */}
        <div className="px-6 py-3 flex justify-center">
          <MinangOrnament className="minang-ornament-sidebar w-full h-5" />
        </div>

        {/* Sidebar Footer */}
        <div className="p-4" style={{ borderTop: "1px solid var(--raso-border)" }}>
          <div className="flex items-center gap-3 px-1">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#d9a03d] to-[#a06b1e] flex items-center justify-center text-xs font-bold text-white shadow-lg shadow-[#d9a03d]/10">
              R
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold tracking-wide" style={{ color: "var(--raso-text-primary)" }}>
                RASO AI
              </p>
              <p className="text-[10px] mt-0.5" style={{ color: "var(--raso-text-muted)" }}>
                v1.0 · Kuliner Padang
              </p>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative min-w-0">
        {/* Ambient background orbs */}
        <div className="orb orb-1" />
        <div className="orb orb-2" />
        <div className="orb orb-3" />
        <div className="absolute inset-0 bg-gradient-radial pointer-events-none" />

        {/* Header */}
        <header
          className="relative h-[56px] flex items-center justify-between px-5 glass shrink-0 z-10"
          style={{ borderBottom: "1px solid var(--raso-border)" }}
        >
          <div className="flex items-center gap-3">
            <button
              className="md:hidden p-1.5 rounded-lg transition-all duration-200"
              style={{ color: "var(--raso-text-muted)" }}
              onClick={() => setSidebarOpen(!sidebarOpen)}
            >
              {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#d9a03d] to-[#a06b1e] flex items-center justify-center shadow-lg glow-amber-sm">
                <span className="text-base">🥘</span>
              </div>
              <div>
                <h1 className="font-semibold text-sm tracking-tight" style={{ color: "var(--raso-text-primary)" }}>
                  RASO AI
                </h1>
                <p className="text-[10px] -mt-0.5 tracking-wide" style={{ color: "var(--raso-text-muted)" }}>
                  Asisten Kuliner Padang
                </p>
              </div>
              {/* Ornamen Minang kecil di header */}
              <MinangOrnamentSmall className="minang-ornament-header hidden sm:block w-16 h-4 ml-2" />
            </div>
          </div>
          <div className="flex items-center gap-2">
            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="theme-toggle"
              aria-label={theme === "dark" ? "Beralih ke mode terang" : "Beralih ke mode gelap"}
              title={theme === "dark" ? "Mode Terang" : "Mode Gelap"}
            >
              {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            </button>

            {/* Online Status */}
            <div className="status-online flex items-center gap-1.5 px-2.5 py-1 rounded-full">
              <div className="status-dot w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-[10px] font-medium tracking-wide">Online</span>
            </div>
          </div>
        </header>

        {/* Messages Area */}
        {isEmptyChat ? (
          /* Welcome / Empty State */
          <div className="flex-1 flex flex-col items-center justify-center p-6 animate-fade-in-up relative">
            {/* Opsi 1: Rumah Gadang Watermark Background */}
            <RumahGadangBg />

            <div className="text-center max-w-xl relative z-10">
              {/* Logo with animated ring */}
              <div className="relative w-24 h-24 mx-auto mb-8">
                <div className="logo-ring w-full h-full rounded-2xl bg-gradient-to-br from-[#d9a03d] to-[#8b5a1b] flex items-center justify-center shadow-2xl glow-amber animate-float">
                  <span className="text-5xl drop-shadow-lg">🥘</span>
                </div>
              </div>

              <h2 className="text-3xl font-bold mb-3 tracking-tight leading-tight">
                Selamat Datang di{" "}
                <span className="gradient-text">RASO AI</span>
              </h2>
              <p className="text-sm mb-10 leading-relaxed max-w-md mx-auto" style={{ color: "var(--raso-text-secondary)" }}>
                Asisten AI cerdas Anda untuk eksplorasi kuliner khas Sumatera
                Barat. Tanyakan resep, bahan, atau kandungan gizi — atau unggah
                foto makanan untuk dianalisis!
              </p>

              {/* Suggestion Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-lg mx-auto">
                {SUGGESTIONS.map((suggestion, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSend(suggestion.text)}
                    className="glass-card flex items-start gap-3.5 px-4 py-4 rounded-2xl text-left group"
                    style={{ animationDelay: `${idx * 80}ms` }}
                  >
                    <span
                      className="mt-0.5 transition-colors duration-300 shrink-0 group-hover:text-[var(--raso-accent-hover)]"
                      style={{ color: "var(--raso-accent)", opacity: 0.6 }}
                    >
                      {suggestion.icon}
                    </span>
                    <div className="min-w-0">
                      <span
                        className="text-[13px] font-medium leading-snug block transition-colors duration-300 group-hover:text-[var(--raso-accent-hover)]"
                        style={{ color: "var(--raso-text-primary)" }}
                      >
                        {suggestion.text}
                      </span>
                      <span className="text-[11px] mt-0.5 block" style={{ color: "var(--raso-text-muted)" }}>
                        {suggestion.subtitle}
                      </span>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          /* Chat Messages */
          <ScrollArea className="flex-1 w-full min-h-0">
            <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6">
              <div className="flex flex-col gap-6 pb-4">
                {messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex gap-3 ${msg.role === "user" ? "justify-end animate-slide-in-right" : "justify-start animate-slide-in-left"}`}
                  >
                    {/* AI Avatar */}
                    {msg.role === "assistant" && (
                      <Avatar className="w-8 h-8 shrink-0 mt-1 rounded-xl bg-gradient-to-br from-[#d9a03d]/15 to-[#a06b1e]/15 ring-1 ring-[#d9a03d]/15">
                        <AvatarFallback className="bg-transparent text-[#d9a03d] text-[10px] font-bold rounded-xl">
                          AI
                        </AvatarFallback>
                      </Avatar>
                    )}

                    {/* Message Content */}
                    <div
                      className={`flex flex-col gap-2.5 max-w-[85%] sm:max-w-[75%] ${msg.role === "user" ? "items-end" : "items-start"}`}
                    >
                      {/* Image Attachment */}
                      {msg.image && (
                        <div className="relative overflow-hidden rounded-2xl shadow-xl animate-scale-in" style={{ border: "1px solid var(--raso-border)" }}>
                          <img
                            src={msg.image}
                            alt="Uploaded food"
                            className="max-w-[280px] max-h-[200px] object-cover"
                          />
                          <div className="absolute inset-0 bg-gradient-to-t from-black/25 to-transparent pointer-events-none" />
                        </div>
                      )}

                      {/* Text Bubble */}
                      <div
                        className={`px-4 py-3 ${
                          msg.role === "user"
                            ? "msg-bubble-user"
                            : "msg-bubble-ai"
                        }`}
                      >
                        {msg.role === "assistant" ? (
                          <div className="prose-chat">
                            <ReactMarkdown 
                              remarkPlugins={[remarkGfm]}
                              components={{
                                code(props) {
                                  const { node, className, children, ...rest } = props;
                                  const inline = !node?.position?.start.line || node.position.start.line === node.position.end.line;
                                  const match = /language-(\w+)/.exec(className || "");
                                  
                                  if (match && match[1] === "nutrition_json") {
                                    const dataString = Array.isArray(children) ? children.join('') : String(children);
                                    return <NutritionPieChart dataString={dataString.trim()} />;
                                  }
                                  return (
                                    <code className={className} {...rest}>
                                      {children}
                                    </code>
                                  );
                                },
                              }}
                            >
                              {msg.content || "..."}
                            </ReactMarkdown>
                          </div>
                        ) : (
                          <p className="text-sm leading-relaxed">
                            {msg.content}
                          </p>
                        )}
                      </div>
                    </div>

                    {/* User Avatar */}
                    {msg.role === "user" && (
                      <Avatar
                        className="w-8 h-8 shrink-0 mt-1 rounded-xl ring-1"
                        style={{
                          background: "var(--raso-user-avatar-bg)",
                          "--tw-ring-color": "var(--raso-user-avatar-ring)",
                        } as React.CSSProperties}
                      >
                        <AvatarFallback
                          className="bg-transparent text-[10px] font-bold rounded-xl"
                          style={{ color: "var(--raso-user-avatar-text)" }}
                        >
                          U
                        </AvatarFallback>
                      </Avatar>
                    )}
                  </div>
                ))}

                {/* Loading / Typing Indicator */}
                {isLoading && (
                  <div className="flex gap-3 animate-fade-in-up">
                    <Avatar className="w-8 h-8 shrink-0 rounded-xl bg-gradient-to-br from-[#d9a03d]/15 to-[#a06b1e]/15 ring-1 ring-[#d9a03d]/15">
                      <AvatarFallback className="bg-transparent text-[#d9a03d] text-[10px] font-bold rounded-xl">
                        AI
                      </AvatarFallback>
                    </Avatar>
                    <div className="px-5 py-3.5 msg-bubble-ai flex items-center gap-3">
                      <div className="flex items-center gap-1.5">
                        <div className="w-2 h-2 rounded-full typing-dot" style={{ background: "var(--raso-accent)" }} />
                        <div className="w-2 h-2 rounded-full typing-dot" style={{ background: "var(--raso-accent)" }} />
                        <div className="w-2 h-2 rounded-full typing-dot" style={{ background: "var(--raso-accent)" }} />
                      </div>
                      <span className="text-[11px] font-medium tracking-wide" style={{ color: "var(--raso-text-muted)" }}>
                        Menganalisis...
                      </span>
                    </div>
                  </div>
                )}

                <div ref={scrollRef} />
              </div>
            </div>
          </ScrollArea>
        )}

        {/* Input Area — Floating ChatGPT style */}
        <div className="w-full shrink-0 z-10 pb-4 pt-2 px-4">
          <div className="max-w-3xl mx-auto">
            {/* Image Preview */}
            {previewUrl && (
              <div className="mb-3 animate-scale-in">
                <div className="relative inline-block group">
                  <img
                    src={previewUrl}
                    alt="Preview"
                    className="h-24 rounded-xl object-cover shadow-xl"
                    style={{ border: "1px solid var(--raso-border)" }}
                  />
                  <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 rounded-xl transition-opacity duration-200" />
                  <button
                    onClick={clearImage}
                    className="absolute -top-2 -right-2 hover:bg-red-500/80 rounded-full w-6 h-6 flex items-center justify-center text-xs shadow-lg transition-all duration-200 hover:scale-110"
                    style={{
                      background: "var(--raso-close-btn-bg)",
                      border: "1px solid var(--raso-border)",
                      color: "var(--raso-text-secondary)",
                    }}
                  >
                    <X size={12} />
                  </button>
                </div>
              </div>
            )}

            {/* Input Container */}
            <div
              className="input-container relative flex items-center gap-2 backdrop-blur-2xl rounded-2xl pl-4 pr-2 py-2"
              style={{
                background: "var(--raso-bg-input)",
                border: "1px solid var(--raso-border)",
                boxShadow: `0 4px 32px var(--raso-shadow-strong), 0 1px 4px var(--raso-shadow)`,
              }}
            >
              <input
                type="file"
                accept="image/*"
                className="hidden"
                ref={fileInputRef}
                onChange={handleImageSelect}
              />
              <button
                className="transition-all duration-200 p-2 rounded-xl"
                style={{ color: "var(--raso-text-muted)" }}
                onClick={() => fileInputRef.current?.click()}
                aria-label="Upload gambar"
              >
                <ImageIcon size={20} />
              </button>

              <Input
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSend();
                  }
                }}
                placeholder="Tanyakan tentang kuliner Padang..."
                className="flex-1 bg-transparent border-none shadow-none focus-visible:ring-0 px-2 text-sm"
                style={{
                  color: "var(--raso-text-primary)",
                  "--tw-placeholder-opacity": "1",
                } as React.CSSProperties}
              />

              <Button
                onClick={() => handleSend()}
                disabled={(!input.trim() && !selectedImage) || isLoading}
                className="btn-send rounded-xl w-10 h-10 p-0 bg-gradient-to-br from-[#d9a03d] to-[#a06b1e] hover:from-[#e8c06a] hover:to-[#c47a20] text-white flex items-center justify-center disabled:opacity-20 disabled:from-neutral-500 disabled:to-neutral-500 transition-all duration-300 shadow-lg shadow-[#d9a03d]/10 disabled:shadow-none"
                aria-label="Kirim pesan"
              >
                {isLoading ? (
                  <Loader2 size={16} className="animate-spin" />
                ) : (
                  <Send size={16} />
                )}
              </Button>
            </div>

            <p className="disclaimer text-center mt-3">
              RASO AI dapat membuat kesalahan. Periksa info nutrisi untuk diet
              khusus.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
