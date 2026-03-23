import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import Problems from './pages/Problems'
import ProblemDetail from './pages/ProblemDetail'
import Dashboard from './pages/Dashboard'
import { Code2, LayoutDashboard, Zap, Brain } from 'lucide-react'

export default function App() {
  const location = useLocation()

  return (
    <div className="min-h-screen bg-[#0d1117] flex flex-col">
      {/* Navbar */}
      <nav className="border-b border-[#30363d] bg-[#161b22]/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 font-bold text-lg">
            <Zap className="w-6 h-6 text-[#58a6ff]" />
            <span className="text-white">CodeArena</span>
            <span className="text-[#58a6ff]">AI</span>
          </Link>

          <div className="flex items-center gap-1">
            {[
              { to: '/',          icon: Code2,          label: 'Problems'  },
              { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
            ].map(({ to, icon: Icon, label }) => (
              <Link
                key={to}
                to={to}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm transition-colors
                  ${location.pathname === to
                    ? 'bg-[#58a6ff]/15 text-[#58a6ff]'
                    : 'text-[#8b949e] hover:text-[#c9d1d9] hover:bg-[#30363d]'}`}
              >
                <Icon className="w-4 h-4" />
                {label}
              </Link>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <span className="flex items-center gap-1 text-xs text-[#3fb950] bg-[#3fb950]/10 border border-[#3fb950]/30 px-2 py-1 rounded-full">
              <Brain className="w-3 h-3" /> AI Active
            </span>
          </div>
        </div>
      </nav>

      {/* Pages */}
      <AnimatePresence mode="wait">
        <motion.main
          key={location.pathname}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: 0.2 }}
          className="flex-1"
        >
          <Routes>
            <Route path="/"               element={<Problems />}      />
            <Route path="/problem/:slug"  element={<ProblemDetail />} />
            <Route path="/dashboard"      element={<Dashboard />}     />
          </Routes>
        </motion.main>
      </AnimatePresence>
    </div>
  )
}
