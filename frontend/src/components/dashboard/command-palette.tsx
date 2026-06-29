"use client";

import { useState, useEffect, useCallback } from "react";
import { 
  Search, 
  Video, 
  Scissors, 
  Folder, 
  Settings, 
  HelpCircle, 
  LogOut, 
  Plus, 
  Layout, 
  Zap,
  Command as CommandIcon,
  X
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useRouter } from "next/navigation";
import { cn } from "@/lib/utils";

const items = [
  { id: "upload", title: "Upload Video", icon: Video, shortcut: "U", category: "Actions", path: "/upload" },
  { id: "projects", title: "Browse Projects", icon: Folder, shortcut: "P", category: "Navigation", path: "/dashboard" },
  { id: "library", title: "Open Library", icon: Layout, shortcut: "L", category: "Navigation", path: "/library" },
  { id: "clips", title: "Recent Clips", icon: Scissors, shortcut: "C", category: "Navigation", path: "/library?tab=clips" },
  { id: "new", title: "New Project", icon: Plus, shortcut: "N", category: "Actions", path: "/dashboard" },
  { id: "settings", title: "Account Settings", icon: Settings, shortcut: "S", category: "System", path: "/dashboard" },
  { id: "help", title: "Help & Documentation", icon: HelpCircle, shortcut: "H", category: "System", path: "/" },
  { id: "logout", title: "Logout", icon: LogOut, shortcut: "Q", category: "System", path: "/login" },
];

export function CommandPalette() {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const router = useRouter();

  const toggle = useCallback(() => setIsOpen(open => !open), []);

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        toggle();
      }
      if (e.key === "Escape") {
        setIsOpen(false);
      }
    };

    document.addEventListener("keydown", down);
    return () => document.removeEventListener("keydown", down);
  }, [toggle]);

  const filteredItems = items.filter(item => 
    item.title.toLowerCase().includes(query.toLowerCase()) ||
    item.category.toLowerCase().includes(query.toLowerCase())
  );

  // Reset index when query changes
  const handleQueryChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setQuery(e.target.value);
    setSelectedIndex(0);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex(i => (i + 1) % filteredItems.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex(i => (i - 1 + filteredItems.length) % filteredItems.length);
    } else if (e.key === "Enter") {
      const selected = filteredItems[selectedIndex];
      if (selected) {
        router.push(selected.path);
        setIsOpen(false);
      }
    }
  };

  return (
    <>
      {/* Trigger Button (Visible in UI) */}
      <button 
        onClick={toggle}
        className="hidden md:flex items-center gap-3 px-4 h-10 bg-white/5 border border-white/10 rounded-xl text-slate-500 hover:text-white hover:bg-white/10 transition-all group"
      >
        <Search className="h-4 w-4" />
        <span className="text-xs font-medium">Quick search...</span>
        <div className="flex items-center gap-1 px-1.5 py-0.5 rounded bg-white/5 border border-white/10 text-[10px] font-bold text-slate-600 group-hover:text-cyan-400 group-hover:border-cyan-500/30 transition-colors">
          <CommandIcon className="h-2.5 w-2.5" />
          <span>K</span>
        </div>
      </button>

      <AnimatePresence>
        {isOpen && (
          <div className="fixed inset-0 z-[100] flex items-start justify-center pt-[15vh] px-4">
            {/* Backdrop */}
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsOpen(false)}
              className="absolute inset-0 bg-[#020609]/80 backdrop-blur-md"
            />

            {/* Modal */}
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: -20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: -20 }}
              className="relative w-full max-w-2xl bg-[#0b1522] border border-white/10 rounded-[2.5rem] shadow-[0_32px_64px_-16px_rgba(0,0,0,0.5)] overflow-hidden flex flex-col"
            >
              <div className="relative border-b border-white/5 p-6 flex items-center">
                <Search className="h-6 w-6 text-cyan-400 mr-4" />
                <input 
                  autoFocus
                  placeholder="Type a command or search..."
                  value={query}
                  onChange={handleQueryChange}
                  onKeyDown={handleKeyDown}
                  className="flex-1 bg-transparent border-none p-0 text-lg text-white focus:ring-0 placeholder:text-slate-600 font-medium"
                />
                <button 
                  onClick={() => setIsOpen(false)}
                  className="h-8 w-8 rounded-full bg-white/5 flex items-center justify-center text-slate-500 hover:text-white"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              <div className="flex-1 overflow-y-auto max-h-[60vh] p-4 custom-scrollbar">
                {filteredItems.length === 0 ? (
                  <div className="py-12 text-center text-slate-500">
                    <Zap className="h-8 w-8 mx-auto mb-4 text-slate-700" />
                    <p className="text-sm font-medium">No results found for &quot;{query}&quot;</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {/* Group by category */}
                    {["Actions", "Navigation", "System"].map(cat => {
                      const catItems = filteredItems.filter(i => i.category === cat);
                      if (catItems.length === 0) return null;
                      return (
                        <div key={cat} className="space-y-1">
                          <h3 className="px-4 py-2 text-[10px] font-black uppercase tracking-widest text-slate-600">{cat}</h3>
                          {catItems.map((item) => {
                            const globalIndex = filteredItems.indexOf(item);
                            const isActive = globalIndex === selectedIndex;
                            return (
                              <button
                                key={item.id}
                                onClick={() => {
                                  router.push(item.path);
                                  setIsOpen(false);
                                }}
                                onMouseEnter={() => setSelectedIndex(globalIndex)}
                                className={cn(
                                  "w-full flex items-center justify-between px-4 py-3.5 rounded-2xl transition-all group",
                                  isActive ? "bg-white/5 border border-white/10" : "border border-transparent"
                                )}
                              >
                                <div className="flex items-center gap-4">
                                  <div className={cn(
                                    "h-10 w-10 rounded-xl flex items-center justify-center transition-colors",
                                    isActive ? "bg-cyan-500 text-slate-950" : "bg-white/5 text-slate-400 group-hover:text-white"
                                  )}>
                                    <item.icon className="h-5 w-5" />
                                  </div>
                                  <span className={cn(
                                    "font-bold transition-colors",
                                    isActive ? "text-white" : "text-slate-400 group-hover:text-white"
                                  )}>
                                    {item.title}
                                  </span>
                                </div>
                                <div className={cn(
                                  "px-2 py-1 rounded bg-white/5 border border-white/10 text-[10px] font-black uppercase transition-all",
                                  isActive ? "text-cyan-400 border-cyan-500/30" : "text-slate-600 opacity-0 group-hover:opacity-100"
                                )}>
                                  {item.shortcut}
                                </div>
                              </button>
                            );
                          })}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              <div className="p-4 bg-white/[0.02] border-t border-white/5 flex items-center justify-between text-[10px] font-black uppercase text-slate-600 tracking-widest">
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-1.5"><span className="px-1 py-0.5 rounded bg-white/10 border border-white/10">↵</span> Select</div>
                  <div className="flex items-center gap-1.5"><span className="px-1 py-0.5 rounded bg-white/10 border border-white/10">↑↓</span> Navigate</div>
                </div>
                <div className="flex items-center gap-1.5"><span className="px-1 py-0.5 rounded bg-white/10 border border-white/10">ESC</span> Close</div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      <style jsx global>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.1);
          border-radius: 10px;
        }
      `}</style>
    </>
  );
}
