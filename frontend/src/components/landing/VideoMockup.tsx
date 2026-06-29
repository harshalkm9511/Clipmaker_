"use client";

import { motion, useMotionValue, useSpring, useTransform } from "framer-motion";
import { Radio, Sparkles, Star } from "lucide-react";

export function VideoMockup() {
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const mouseXSpring = useSpring(x);
  const mouseYSpring = useSpring(y);

  const rotateX = useTransform(mouseYSpring, [-0.5, 0.5], ["10deg", "-10deg"]);
  const rotateY = useTransform(mouseXSpring, [-0.5, 0.5], ["-10deg", "10deg"]);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;
    const mouseX = e.clientX - rect.left;
    const mouseY = e.clientY - rect.top;

    const xPct = mouseX / width - 0.5;
    const yPct = mouseY / height - 0.5;

    x.set(xPct);
    y.set(yPct);
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  return (
    <div 
      className="relative flex h-[500px] w-full items-center justify-center [perspective:1000px] md:h-[700px]"
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
    >
      {/* Main Video Card */}
      <motion.div
        style={{
          rotateX,
          rotateY,
          transformStyle: "preserve-3d",
        }}
        className="relative h-[480px] w-[270px] rounded-2xl border border-white/20 bg-slate-900/40 p-1 shadow-2xl backdrop-blur-2xl md:h-[580px] md:w-[320px]"
      >
        <div className="h-full w-full overflow-hidden rounded-xl bg-gradient-to-br from-slate-900 to-black relative">
          {/* Mock Video Content */}
          <div className="absolute inset-0 flex flex-col justify-end p-6 bg-gradient-to-t from-black via-transparent to-transparent">
            <div className="space-y-4">
              <div className="h-2 w-2/3 rounded-full bg-white/40" />
              <div className="h-2 w-full rounded-full bg-white/20" />
              <div className="h-2 w-3/4 rounded-full bg-white/20" />
            </div>
            
            <div className="mt-8 flex items-center justify-between">
              <div className="flex -space-x-2">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-8 w-8 rounded-full border-2 border-slate-900 bg-slate-700" />
                ))}
              </div>
              <div className="flex items-center gap-1 text-cyan-400">
                <Star className="h-4 w-4 fill-current" />
                <span className="text-sm font-bold text-white">98% Match</span>
              </div>
            </div>
          </div>
          
          {/* Overlaying UI elements */}
          <div className="absolute top-6 left-6 right-6 flex items-center justify-between">
            <div className="rounded-full bg-black/40 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-white backdrop-blur-md">
              00:42 / 12:05
            </div>
            <div className="rounded-full bg-cyan-500/20 border border-cyan-500/40 px-3 py-1 text-[10px] font-bold text-cyan-300 backdrop-blur-md">
              AUTO-CLIP
            </div>
          </div>
        </div>

        {/* Floating Emotion Map */}
        <motion.div
          style={{
            translateZ: "80px",
          }}
          className="absolute -right-20 top-20 w-64 rounded-xl border border-white/10 bg-white/5 p-4 shadow-2xl backdrop-blur-xl md:-right-24"
        >
          <div className="mb-3 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Radio className="h-4 w-4 text-rose-400 animate-pulse" />
              <span className="text-sm font-semibold text-white">Emotion intensity</span>
            </div>
          </div>
          <div className="space-y-3">
            {[
              { label: "Engagement", value: "92%", color: "bg-cyan-500" },
              { label: "Sentiment", value: "85%", color: "bg-emerald-500" },
              { label: "Retention", value: "96%", color: "bg-rose-500" },
            ].map((item) => (
              <div key={item.label}>
                <div className="mb-1 flex justify-between text-[10px] uppercase tracking-wider text-slate-400">
                  <span>{item.label}</span>
                  <span className="text-white">{item.value}</span>
                </div>
                <div className="h-1.5 w-full rounded-full bg-white/10">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: item.value }}
                    transition={{ duration: 1, delay: 0.5 }}
                    className={`h-full rounded-full ${item.color}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Floating Prompt Tag */}
        <motion.div
          style={{
            translateZ: "50px",
          }}
          className="absolute -left-16 bottom-20 w-56 rounded-xl border border-white/10 bg-white/5 p-4 shadow-2xl backdrop-blur-xl md:-left-20"
        >
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Sparkles className="h-4 w-4 text-yellow-400" />
            AI Highlights
          </div>
          <p className="mt-2 text-xs leading-relaxed text-slate-400">
            &quot;Found high-intensity segment at 04:22 where host discusses revenue growth.&quot;
          </p>
        </motion.div>

        {/* Floating Score Badge */}
        <motion.div
          style={{
            translateZ: "120px",
          }}
          className="absolute -right-8 bottom-32 flex h-16 w-16 items-center justify-center rounded-full border border-cyan-500/50 bg-cyan-500/20 shadow-[0_0_20px_rgba(34,211,238,0.4)] backdrop-blur-md"
        >
          <div className="text-center">
            <p className="text-xs font-bold text-cyan-300">SCORE</p>
            <p className="text-lg font-black text-white leading-tight">9.8</p>
          </div>
        </motion.div>
      </motion.div>

      {/* Decorative Orbs */}
      <div className="absolute -z-10 h-[400px] w-[400px] rounded-full bg-cyan-500/10 blur-[100px]" />
      <div className="absolute -z-10 right-0 top-0 h-[300px] w-[300px] rounded-full bg-purple-500/10 blur-[100px]" />
    </div>
  );
}
