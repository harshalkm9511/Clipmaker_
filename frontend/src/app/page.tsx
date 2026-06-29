"use client";

import { motion, Variants } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  Bot,
  Captions,
  Check,
  ChevronDown,
  Clapperboard,
  Download,
  Film,
  HeartPulse,
  Megaphone,
  MessageSquareText,
  Mic2,
  Play,
  Scissors,
  Sparkles,
  Square,
  Star,
  Users,
  WandSparkles,
} from "lucide-react";
import Link from "next/link";

import dynamic from "next/dynamic";
import { AppLogo } from "@/components/ui/app-logo";
import { Button } from "@/components/ui/button";

const ThreeBackground = dynamic(() => import("@/components/landing/ThreeBackground").then((mod) => mod.ThreeBackground), { ssr: false });
const VideoMockup = dynamic(() => import("@/components/landing/VideoMockup").then((mod) => mod.VideoMockup), { ssr: false });

const creators = ["CreatorLab", "PodForge", "EduCast", "Spark Agency", "MarketFlow"];

const features = [
  {
    title: "AI Highlight Detection",
    description: "Our proprietary AI scans for viral potential, detecting hooks and punchy segments automatically.",
    icon: Bot,
    gradient: "from-blue-500/20 to-cyan-500/20",
  },
  {
    title: "Emotion-Based Clipping",
    description: "Automatically identify high-energy moments, laughter, or deep emotional breakthroughs.",
    icon: HeartPulse,
    gradient: "from-rose-500/20 to-purple-500/20",
  },
  {
    title: "Custom Prompt Clipping",
    description: "Guide the AI with specific instructions. 'Find all moments where we discuss pricing models'.",
    icon: MessageSquareText,
    gradient: "from-amber-500/20 to-orange-500/20",
  },
  {
    title: "Dynamic Auto-Captions",
    description: "Pro-level captions that stop the scroll. Fully customizable styles and animations.",
    icon: Captions,
    gradient: "from-emerald-500/20 to-teal-500/20",
  },
  {
    title: "Multi-Format Smart Crop",
    description: "Instantly export in 9:16, 1:1, or 16:9. AI keeps the subject centered every time.",
    icon: Square,
    gradient: "from-indigo-500/20 to-blue-500/20",
  },
  {
    title: "Viral Clip Scoring",
    description: "Get a confidence score for every clip based on historical social media performance data.",
    icon: Star,
    gradient: "from-yellow-500/20 to-amber-500/20",
  },
];

const steps = [
  { title: "Upload", description: "Drop your video or paste a YouTube link.", icon: Clapperboard },
  { title: "Analyze", description: "AI scans content, emotion, and context.", icon: WandSparkles },
  { title: "Generate", description: "Review AI-suggested viral clips.", icon: Scissors },
  { title: "Edit", description: "Refine captions and framing in seconds.", icon: Film },
  { title: "Export", description: "Download and publish to all socials.", icon: Download },
];

const useCases = [
  { label: "Creators", icon: Users, color: "text-blue-400" },
  { label: "Podcasts", icon: Mic2, color: "text-rose-400" },
  { label: "Educators", icon: BookOpen, color: "text-emerald-400" },
  { label: "Agencies", icon: Sparkles, color: "text-purple-400" },
  { label: "Marketers", icon: Megaphone, color: "text-amber-400" },
];

const pricingPlans = [
  {
    name: "Starter",
    price: "$0",
    description: "Perfect for testing the AI clipping workflow.",
    perks: ["5 clips per month", "720p exports", "Standard AI detection", "Basic captions"],
    cta: "Start Free",
    featured: false,
  },
  {
    name: "Pro",
    price: "$29",
    description: "For consistent creators and small teams.",
    perks: ["Unlimited clips", "1080p exports", "Emotion detection", "Prompt-based clipping", "Clip scoring"],
    cta: "Get Pro",
    featured: true,
  },
  {
    name: "Agency",
    price: "$99",
    description: "For high-volume production and teams.",
    perks: ["Bulk uploads", "4K exports", "Team collaboration", "Custom branding", "Priority support"],
    cta: "Contact Sales",
    featured: false,
  },
];

const faqs = [
  {
    question: "How accurate is the AI detection?",
    answer: "Our AI models are trained on millions of high-performing short-form videos. It maintains a 95%+ accuracy rate in identifying key hooks and topic shifts.",
  },
  {
    question: "Does it support languages other than English?",
    answer: "Yes! We support over 30 languages for transcription, clipping, and caption generation.",
  },
  {
    question: "Can I export for TikTok, Reels, and Shorts at once?",
    answer: "Absolutely. One-click export generates all the necessary formats for various social platforms simultaneously.",
  },
  {
    question: "What video formats are supported?",
    answer: "We support MP4, MOV, AVI, and direct links from YouTube, Vimeo, and Twitch.",
  },
];

const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
    },
  },
};

const itemVariants: Variants = {
  hidden: { y: 20, opacity: 0 },
  visible: {
    y: 0,
    opacity: 1,
    transition: {
      duration: 0.5,
      ease: "easeInOut",
    },
  },
};

export default function LandingPage() {
  return (
    <div className="relative min-h-screen selection:bg-cyan-500/30 selection:text-cyan-200">
      <ThreeBackground />

      {/* Navigation */}
      <header className="fixed top-0 z-50 w-full border-b border-white/5 bg-[#04111f]/60 backdrop-blur-xl">
        <nav className="mx-auto flex h-20 max-w-7xl items-center justify-between px-6 md:px-12">
          <AppLogo />
          <div className="hidden items-center gap-8 text-sm font-medium text-slate-400 md:flex">
            <a href="#features" className="transition-colors hover:text-white">Features</a>
            <a href="#how-it-works" className="transition-colors hover:text-white">Workflow</a>
            <a href="#pricing" className="transition-colors hover:text-white">Pricing</a>
            <a href="#faq" className="transition-colors hover:text-white">FAQ</a>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost" className="text-slate-300 hover:text-white">Log in</Button>
            </Link>
            <Link href="/signup">
              <Button className="bg-cyan-500 font-bold text-slate-900 hover:bg-cyan-400">
                Start Free
              </Button>
            </Link>
          </div>
        </nav>
      </header>

      <main>
        {/* Hero Section */}
        <section className="relative flex min-h-screen items-center px-6 pt-20 md:px-12 lg:pt-0">
          <div className="mx-auto grid max-w-7xl gap-12 lg:grid-cols-2 lg:items-center">
            <motion.div
              initial={{ opacity: 0, x: -50 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8, ease: "easeInOut" }}
            >
              <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-cyan-500/20 bg-cyan-500/5 px-4 py-1.5 text-xs font-semibold uppercase tracking-wider text-cyan-300 backdrop-blur-md">
                <Sparkles className="h-3.5 w-3.5" />
                Next-Gen AI Clipping Engine
              </div>
              <h1 className="text-display text-5xl font-black leading-[1.1] text-white md:text-7xl">
                Turn Long Videos Into <span className="text-glow">Smart Clips</span> With AI
              </h1>
              <p className="mt-8 max-w-xl text-lg leading-relaxed text-slate-400 md:text-xl">
                The most advanced AI video platform for creators. Extract viral highlights, detect emotions, and generate studio-quality captions in seconds.
              </p>
              <div className="mt-10 flex flex-wrap gap-5">
                <Link href="/signup">
                  <Button size="lg" className="h-14 px-8 text-base bg-cyan-500 text-slate-900 hover:bg-cyan-400 shimmer">
                    Get Started Now
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Button>
                </Link>
                <Button size="lg" variant="secondary" className="glass-panel h-14 px-8 text-base border-white/10 hover:bg-white/5">
                  <Play className="mr-2 h-5 w-5 fill-current" />
                  Watch Demo
                </Button>
              </div>
              
              <div className="mt-12 flex items-center gap-6">
                <div className="flex -space-x-3">
                  {[1, 2, 3, 4].map((i) => (
                    <div key={i} className="h-10 w-10 rounded-full border-2 border-[#04111f] bg-slate-800" />
                  ))}
                </div>
                <p className="text-sm text-slate-500">
                  Joined by <span className="font-bold text-white">2,000+</span> creators this week
                </p>
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 1, delay: 0.2 }}
              className="relative"
            >
              <VideoMockup />
            </motion.div>
          </div>
        </section>

        {/* Trusted By */}
        <section className="border-y border-white/5 bg-white/[0.02] py-12 backdrop-blur-sm">
          <div className="mx-auto max-w-7xl px-6 md:px-12">
            <p className="text-center text-xs font-bold uppercase tracking-[0.3em] text-slate-500">
              Powering the next generation of content
            </p>
            <div className="mt-10 flex flex-wrap items-center justify-center gap-x-16 gap-y-8 opacity-40 grayscale transition-all hover:opacity-100 hover:grayscale-0">
              {creators.map((name) => (
                <span key={name} className="text-2xl font-black text-white/60 hover:text-white">
                  {name}
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section id="features" className="py-24 px-6 md:px-12">
          <div className="mx-auto max-w-7xl">
            <div className="max-w-3xl">
              <h2 className="text-display text-4xl font-bold text-white md:text-5xl">
                The toolkit designed for <span className="text-glow">viral growth</span>
              </h2>
              <p className="mt-6 text-lg text-slate-400">
                Everything you need to automate your short-form production line. Built by creators, for creators.
              </p>
            </div>

            <motion.div
              variants={containerVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              className="mt-16 grid gap-6 sm:grid-cols-2 lg:grid-cols-3"
            >
              {features.map((feature) => (
                <motion.div
                  key={feature.title}
                  variants={itemVariants}
                  className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/[0.03] p-8 transition-all hover:border-cyan-500/30 hover:bg-white/[0.06]"
                >
                  <div className={`absolute -right-4 -top-4 h-32 w-32 rounded-full bg-gradient-to-br ${feature.gradient} blur-3xl transition-opacity opacity-0 group-hover:opacity-100`} />
                  <div className="relative z-10">
                    <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                      <feature.icon className="h-6 w-6" />
                    </div>
                    <h3 className="text-xl font-bold text-white">{feature.title}</h3>
                    <p className="mt-4 leading-relaxed text-slate-400">
                      {feature.description}
                    </p>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </div>
        </section>

        {/* How It Works */}
        <section id="how-it-works" className="py-24 px-6 md:px-12 bg-white/[0.02] border-y border-white/5">
          <div className="mx-auto max-w-7xl">
            <div className="text-center">
              <h2 className="text-display text-4xl font-bold text-white md:text-5xl">Simple workflow, <span className="text-glow">massive output</span></h2>
              <p className="mt-6 text-slate-400 max-w-2xl mx-auto text-lg">
                Upload your long-form content and let our AI do the heavy lifting.
              </p>
            </div>

            <div className="mt-20 relative">
              <div className="absolute top-1/2 left-0 w-full h-0.5 bg-white/5 -translate-y-1/2 hidden lg:block" />
              <div className="grid gap-12 lg:grid-cols-5">
                {steps.map((step, idx) => (
                  <motion.div
                    key={step.title}
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.1 }}
                    viewport={{ once: true }}
                    className="relative text-center"
                  >
                    <div className="mx-auto mb-8 flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-900 border border-white/10 text-cyan-400 relative z-10 shadow-2xl">
                      <step.icon className="h-7 w-7" />
                      <div className="absolute -top-3 -right-3 h-8 w-8 rounded-full bg-cyan-500 text-slate-900 flex items-center justify-center font-black text-xs">
                        {idx + 1}
                      </div>
                    </div>
                    <h3 className="text-lg font-bold text-white">{step.title}</h3>
                    <p className="mt-3 text-sm text-slate-500 leading-relaxed">
                      {step.description}
                    </p>
                  </motion.div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-24 px-6 md:px-12">
          <div className="mx-auto max-w-7xl text-center">
            <h2 className="text-display text-4xl font-bold text-white">Built for <span className="text-glow">every vertical</span></h2>
            <div className="mt-16 flex flex-wrap justify-center gap-6">
              {useCases.map((uc) => (
                <div key={uc.label} className="group glass-panel rounded-2xl border border-white/5 p-8 w-full sm:w-48 text-center transition-all hover:-translate-y-2 hover:border-white/20">
                  <uc.icon className={`mx-auto h-10 w-10 ${uc.color} mb-4`} />
                  <p className="font-bold text-white">{uc.label}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Pricing */}
        <section id="pricing" className="py-24 px-6 md:px-12 relative overflow-hidden">
          <div className="absolute -left-24 top-0 h-96 w-96 rounded-full bg-cyan-500/5 blur-[120px]" />
          <div className="mx-auto max-w-7xl">
            <div className="text-center mb-16">
              <h2 className="text-display text-4xl font-bold text-white">Simple, <span className="text-glow">transparent</span> pricing</h2>
              <p className="mt-6 text-slate-400">Scale your content without breaking the bank.</p>
            </div>

            <div className="grid gap-8 lg:grid-cols-3">
              {pricingPlans.map((plan) => (
                <div
                  key={plan.name}
                  className={`relative overflow-hidden rounded-3xl border ${
                    plan.featured ? "border-cyan-500/50 bg-cyan-500/[0.03] shimmer" : "border-white/10 bg-white/[0.02]"
                  } p-10 transition-all hover:scale-[1.02]`}
                >
                  {plan.featured && (
                    <div className="absolute top-0 right-0 rounded-bl-2xl bg-cyan-500 px-4 py-1 text-xs font-black uppercase text-slate-900">
                      Most Popular
                    </div>
                  )}
                  <h3 className="text-xl font-bold text-white">{plan.name}</h3>
                  <div className="mt-6 flex items-baseline gap-2">
                    <span className="text-5xl font-black text-white">{plan.price}</span>
                    <span className="text-slate-500 font-medium">/month</span>
                  </div>
                  <p className="mt-4 text-sm text-slate-400">{plan.description}</p>
                  
                  <div className="mt-10 space-y-4">
                    {plan.perks.map((perk) => (
                      <div key={perk} className="flex items-center gap-3">
                        <div className="flex h-5 w-5 items-center justify-center rounded-full bg-cyan-500/20 text-cyan-400">
                          <Check className="h-3 w-3" />
                        </div>
                        <span className="text-sm text-slate-300">{perk}</span>
                      </div>
                    ))}
                  </div>

                  <Button
                    className={`mt-10 w-full h-12 text-sm font-bold ${
                      plan.featured ? "bg-cyan-500 text-slate-900 hover:bg-cyan-400" : "glass-panel border-white/10 text-white hover:bg-white/5"
                    }`}
                  >
                    {plan.cta}
                  </Button>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* FAQ */}
        <section id="faq" className="py-24 px-6 md:px-12 bg-white/[0.01]">
          <div className="mx-auto max-w-4xl">
            <h2 className="text-center text-display text-4xl font-bold text-white mb-16">Frequently Asked <span className="text-glow">Questions</span></h2>
            <div className="space-y-4">
              {faqs.map((faq) => (
                <details key={faq.question} className="group glass-panel overflow-hidden rounded-2xl border border-white/5 transition-all">
                  <summary className="flex cursor-pointer items-center justify-between p-6 list-none">
                    <h3 className="text-lg font-bold text-white">{faq.question}</h3>
                    <ChevronDown className="h-5 w-5 text-slate-500 transition-transform group-open:rotate-180" />
                  </summary>
                  <div className="p-6 pt-0 text-slate-400 leading-relaxed border-t border-white/5">
                    {faq.answer}
                  </div>
                </details>
              ))}
            </div>
          </div>
        </section>

        {/* Final CTA */}
        <section className="py-24 px-6 md:px-12 relative">
          <div className="mx-auto max-w-7xl">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="relative overflow-hidden rounded-[2.5rem] border border-cyan-500/30 bg-slate-900/40 p-12 text-center md:p-24 shadow-[0_0_100px_rgba(34,211,238,0.1)] backdrop-blur-2xl"
            >
              <div className="absolute inset-0 -z-10 bg-gradient-to-br from-cyan-500/5 via-transparent to-purple-500/5" />
              <div className="relative z-10">
                <h2 className="text-display text-5xl font-black text-white md:text-7xl">
                  Ready to <span className="text-glow">go viral?</span>
                </h2>
                <p className="mx-auto mt-8 max-w-2xl text-lg text-slate-400 md:text-xl">
                  Join thousands of creators who are already saving hours of work every week with our AI engine.
                </p>
                <div className="mt-12 flex flex-col justify-center gap-5 sm:flex-row">
                  <Link href="/signup">
                    <Button size="lg" className="h-16 px-10 text-lg bg-cyan-500 text-slate-900 hover:bg-cyan-400 shadow-[0_0_20px_rgba(34,211,238,0.4)]">
                      Start Your Free Trial
                      <ArrowRight className="ml-2 h-5 w-5" />
                    </Button>
                  </Link>
                  <Button size="lg" variant="secondary" className="glass-panel h-16 px-10 text-lg border-white/10 hover:bg-white/5 text-white">
                    Talk to an Expert
                  </Button>
                </div>
              </div>
            </motion.div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/5 bg-[#04111f] py-12 px-6 md:px-12">
        <div className="mx-auto max-w-7xl flex flex-col md:flex-row justify-between items-center gap-8">
          <AppLogo />
          <p className="text-sm text-slate-500">
            © 2026 Clipmaker AI. All rights reserved. Built for the future of content.
          </p>
          <div className="flex gap-6 text-sm font-medium text-slate-500">
            <a href="#" className="hover:text-white transition-colors">Privacy</a>
            <a href="#" className="hover:text-white transition-colors">Terms</a>
            <a href="#" className="hover:text-white transition-colors">Twitter</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
