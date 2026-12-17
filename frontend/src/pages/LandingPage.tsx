import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Bot,
  CheckCircle2,
  Compass,
  FileText,
  Layers,
  Map,
  Moon,
  Sparkles,
  Sun,
  Target,
} from 'lucide-react';
import { Logo } from '../components/Logo';
import { Badge, Card } from '../components/UI';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';

const INTERACTIVE_STAGES = [
  {
    level: 'Beginner',
    badge: 'Weeks 1-3',
    color: 'blue' as const,
    skills: ['Python / JS Fundamentals', 'Git & GitHub', 'SQL Basics'],
    project: 'CLI Task Tracker & Relational Schema',
  },
  {
    level: 'Intermediate',
    badge: 'Weeks 4-7',
    color: 'teal' as const,
    skills: ['REST APIs with FastAPI', 'React & TypeScript', 'Automated Testing'],
    project: 'Full-Stack Analytics Dashboard',
  },
  {
    level: 'Advanced',
    badge: 'Weeks 8-10',
    color: 'lavender' as const,
    skills: ['Docker & CI/CD', 'System Design', 'Cloud Deployment'],
    project: 'Containerized Microservice Pipeline',
  },
  {
    level: 'Industry-Ready',
    badge: 'Weeks 11-12',
    color: 'orange' as const,
    skills: ['Resume Optimization', 'Mock Interviews', 'Portfolio Capstone'],
    project: 'Production Capstone + Job Applications',
  },
];

const POPULAR_DOMAINS = [
  { name: 'Software Engineering', roles: 'Full Stack, Software Developer', count: '12+ Core Skills', color: 'border-l-blue-600' },
  { name: 'Data & Artificial Intelligence', roles: 'Data Scientist, AI/ML Engineer, Data Analyst', count: '14+ Core Skills', color: 'border-l-teal-600' },
  { name: 'Cloud & DevOps', roles: 'Cloud Engineer, DevOps Engineer', count: '10+ Core Skills', color: 'border-l-violet-600' },
  { name: 'Cybersecurity', roles: 'Cybersecurity Analyst, SOC Tier 1/2', count: '10+ Core Skills', color: 'border-l-orange-500' },
  { name: 'Design & Product', roles: 'UI/UX Designer, Business Analyst', count: '9+ Core Skills', color: 'border-l-blue-500' },
];

export const LandingPage: React.FC = () => {
  const { darkMode, toggleDarkMode } = useTheme();
  const { user } = useAuth();
  const [activeStage, setActiveStage] = useState(0);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Navbar */}
      <header className="sticky top-0 z-40 bg-white/90 dark:bg-slate-900/90 backdrop-blur border-b border-slate-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link to="/">
            <Logo />
          </Link>
          <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600 dark:text-slate-300">
            <a href="#domains" className="hover:text-blue-600 transition-colors">Domains</a>
            <a href="#features" className="hover:text-blue-600 transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-blue-600 transition-colors">How It Works</a>
            <Link to="/careers" className="hover:text-blue-600 transition-colors">Explore Careers</Link>
          </nav>
          <div className="flex items-center gap-3">
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800"
              aria-label="Toggle dark mode"
            >
              {darkMode ? <Sun className="w-4 h-4 text-orange-400" /> : <Moon className="w-4 h-4" />}
            </button>
            {user ? (
              <Link
                to="/dashboard"
                className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold transition-colors"
              >
                Go to Dashboard
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-3.5 py-2 rounded-xl text-sm font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800"
                >
                  Log In
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold shadow-xs transition-colors"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pt-14 pb-20 grid lg:grid-cols-12 gap-12 items-center">
        <div className="lg:col-span-6 space-y-6">
          <Badge variant="teal">AI-Powered Career Intelligence</Badge>
          <h1 className="font-heading text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-[1.15]">
            Bridge Your Skill Gap.{' '}
            <span className="text-blue-600 dark:text-blue-400">Build Your Future.</span>
          </h1>
          <p className="text-lg text-slate-600 dark:text-slate-300 leading-relaxed max-w-xl">
            SkillWise AI helps college students and job seekers benchmark their current abilities against real-world occupational standards, uncover missing skills, and generate actionable learning roadmaps.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              to={user ? '/dashboard' : '/register'}
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold shadow-sm transition-colors"
            >
              Get Started <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/careers"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-teal-500 text-slate-800 dark:text-slate-100 font-semibold transition-colors"
            >
              <Compass className="w-4 h-4 text-teal-600" /> Explore Careers
            </Link>
          </div>
          <div className="flex items-center gap-6 pt-4 text-sm text-slate-500 dark:text-slate-400">
            <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-teal-600" /> Weighted Skill Scoring</span>
            <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-teal-600" /> Live ESCO & GitHub APIs</span>
            <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-teal-600" /> PDF Resume Matcher</span>
          </div>
        </div>

        {/* Interactive Career Roadmap Illustration */}
        <div className="lg:col-span-6">
          <Card className="p-6 border-slate-200 dark:border-slate-800 shadow-md">
            <div className="flex items-center justify-between mb-5">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-teal-600 dark:text-teal-400">
                  Interactive Roadmap Preview
                </p>
                <h3 className="font-heading font-bold text-lg">Full Stack Developer Path</h3>
              </div>
              <Badge variant="lavender">Click a stage</Badge>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-5">
              {INTERACTIVE_STAGES.map((stage, idx) => (
                <button
                  key={stage.level}
                  onClick={() => setActiveStage(idx)}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    activeStage === idx
                      ? 'border-blue-600 bg-blue-50/80 dark:bg-blue-950/50 shadow-xs'
                      : 'border-slate-200 dark:border-slate-800 hover:border-slate-300'
                  }`}
                >
                  <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400">{stage.badge}</p>
                  <p className="font-semibold text-sm mt-0.5">{stage.level}</p>
                </button>
              ))}
            </div>

            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-sm text-slate-800 dark:text-slate-100">
                  Stage {activeStage + 1}: {INTERACTIVE_STAGES[activeStage].level}
                </span>
                <Badge variant={INTERACTIVE_STAGES[activeStage].color}>
                  {INTERACTIVE_STAGES[activeStage].badge}
                </Badge>
              </div>
              <div className="flex flex-wrap gap-2">
                {INTERACTIVE_STAGES[activeStage].skills.map((s) => (
                  <span
                    key={s}
                    className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-xs font-medium"
                  >
                    {s}
                  </span>
                ))}
              </div>
              <div className="pt-2 border-t border-slate-200 dark:border-slate-700 flex items-center gap-2 text-xs text-slate-600 dark:text-slate-300">
                <Sparkles className="w-4 h-4 text-orange-500 shrink-0" />
                <span>Mini-Project: <strong>{INTERACTIVE_STAGES[activeStage].project}</strong></span>
              </div>
            </div>
          </Card>
        </div>
      </section>

      {/* Popular Career Domains */}
      <section id="domains" className="bg-white dark:bg-slate-900/60 border-y border-slate-200 dark:border-slate-800 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-8 gap-4">
            <div>
              <h2 className="font-heading text-2xl sm:text-3xl font-bold">Popular Career Domains</h2>
              <p className="text-slate-600 dark:text-slate-400 mt-1">
                Explore structured competency benchmarks across high-growth tech and analytics fields.
              </p>
            </div>
            <Link to="/careers" className="text-sm font-semibold text-blue-600 hover:underline inline-flex items-center gap-1">
              View all 10 roles <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {POPULAR_DOMAINS.map((d) => (
              <Card key={d.name} className={`p-5 border-l-4 ${d.color} hover:shadow-md transition-shadow`}>
                <h3 className="font-heading font-semibold text-base">{d.name}</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5">{d.roles}</p>
                <div className="mt-4">
                  <Badge variant="slate">{d.count}</Badge>
                </div>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Platform Features */}
      <section id="features" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="font-heading text-2xl sm:text-3xl font-bold">Everything You Need to Become Job-Ready</h2>
          <p className="text-slate-600 dark:text-slate-400 mt-2">
            Built with transparent scoring methodologies and live external API integrations.
          </p>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[
            { icon: Target, title: 'Weighted Skill Gap Analyzer', desc: 'Evaluates your technical and soft skills against High, Medium, and Low importance role benchmarks.', color: 'text-blue-600 bg-blue-50 dark:bg-blue-950/60' },
            { icon: Map, title: '4-Level Career Roadmaps', desc: 'Generates Beginner-to-Industry-Ready timelines with courses, assignments, projects, and PDF export.', color: 'text-teal-600 bg-teal-50 dark:bg-teal-950/60' },
            { icon: FileText, title: 'PDF Resume Analyzer', desc: 'Extracts skills, education, and projects from your PDF resume to calculate role match and missing keywords.', color: 'text-violet-600 bg-violet-50 dark:bg-violet-950/60' },
            { icon: BookOpen, title: 'Curated Learning Resources', desc: 'Discover top GitHub repositories and YouTube tutorial courses matched to your skill gaps.', color: 'text-orange-600 bg-orange-50 dark:bg-orange-950/60' },
            { icon: Layers, title: 'ESCO & GitHub Resources', desc: 'Enriches career data with European Skills & Occupations (ESCO) and top GitHub open-source repos.', color: 'text-blue-600 bg-blue-50 dark:bg-blue-950/60' },
            { icon: Bot, title: 'AI Career Assistant', desc: 'Context-aware career coach powered by Google Gemini to guide projects and interview prep.', color: 'text-teal-600 bg-teal-50 dark:bg-teal-950/60' },
          ].map((f) => {
            const Icon = f.icon;
            return (
              <Card key={f.title} className="p-6 hover:border-blue-300 dark:hover:border-blue-700 transition-colors">
                <div className={`w-11 h-11 rounded-xl flex items-center justify-center mb-4 ${f.color}`}>
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-heading font-semibold text-lg">{f.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-2 leading-relaxed">{f.desc}</p>
              </Card>
            );
          })}
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-white dark:bg-slate-900/60 border-t border-slate-200 dark:border-slate-800 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-xl mx-auto mb-12">
            <h2 className="font-heading text-2xl sm:text-3xl font-bold">How SkillWise AI Works</h2>
            <p className="text-slate-600 dark:text-slate-400 mt-2">Four structured steps from self-assessment to job readiness.</p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { step: '01', title: 'Create your profile', desc: 'Add your education, experience level, programming languages, and target career role.' },
              { step: '02', title: 'Analyze your skills', desc: 'Run our weighted skill-gap analyzer to benchmark your current proficiency.' },
              { step: '03', title: 'Discover skill gaps', desc: 'See missing skills, improvement priorities, and radar charts comparing current vs. required.' },
              { step: '04', title: 'Generate your personalized roadmap', desc: 'Follow a 4-level timeline with projects, track progress, and export as PDF.' },
            ].map((item) => (
              <Card key={item.step} className="p-6 relative">
                <span className="font-heading text-3xl font-extrabold text-blue-600/20 dark:text-blue-400/20">
                  {item.step}
                </span>
                <h3 className="font-heading font-semibold text-base mt-2">{item.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-2">{item.desc}</p>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 dark:border-slate-800 py-10 bg-slate-50 dark:bg-slate-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <Logo size="sm" />
          <div className="flex flex-wrap gap-6 text-sm text-slate-500 dark:text-slate-400">
            <Link to="/careers" className="hover:text-blue-600">Career Explorer</Link>
            <Link to="/login" className="hover:text-blue-600">Login</Link>
            <Link to="/register" className="hover:text-blue-600">Register</Link>
          </div>
          <p className="text-xs text-slate-500">© {new Date().getFullYear()} SkillWise AI. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};
