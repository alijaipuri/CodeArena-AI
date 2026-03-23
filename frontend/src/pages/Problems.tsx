import { useState, useEffect, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { fetchProblems, fetchTopics, fetchStats } from '../lib/api'
import { difficultyColor, formatAcceptance, getTopicColor, cn } from '../lib/utils'
import { Search, Filter, ChevronLeft, ChevronRight, Loader2, Zap, Trophy, BarChart3 } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import toast from 'react-hot-toast'

interface Problem {
  id: number; leetcode_id: string; title: string; slug: string
  difficulty: string; topics: string[]; acceptance_rate: number | null
}

interface Stats { total_problems: number; by_difficulty: Record<string, number> }

export default function Problems() {
  const [problems, setProblems] = useState<Problem[]>([])
  const [stats, setStats]       = useState<Stats | null>(null)
  const [topics, setTopics]     = useState<string[]>([])
  const [loading, setLoading]   = useState(true)
  const [search, setSearch]     = useState('')
  const [difficulty, setDiff]   = useState<string[]>([])
  const [selTopics, setSelTopics] = useState<string[]>([])
  const [sortBy, setSortBy]     = useState('id')
  const [page, setPage]         = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal]       = useState(0)
  const [diffCounts, setDiffCounts] = useState<Record<string, number>>({})

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, any> = { page, limit: 20, sort_by: sortBy }
      if (search)             params.search     = search
      if (difficulty.length)  params.difficulty = difficulty.join(',')
      if (selTopics.length)   params.topics     = selTopics.join(',')

      const data = await fetchProblems(params)
      setProblems(data.problems)
      setTotal(data.total)
      setTotalPages(data.pages)
      setDiffCounts(data.difficulty_counts || {})
    } catch {
      toast.error('Failed to load problems')
    } finally {
      setLoading(false)
    }
  }, [page, search, difficulty, selTopics, sortBy])

  useEffect(() => { load() }, [load])

  useEffect(() => {
    fetchStats().then(setStats).catch(() => {})
    fetchTopics().then(setTopics).catch(() => {})
  }, [])

  // Debounced search
  useEffect(() => {
    const t = setTimeout(() => { setPage(1); load() }, 400)
    return () => clearTimeout(t)
  }, [search])

  const toggleDiff = (d: string) => {
    setDiff(prev => prev.includes(d) ? prev.filter(x => x !== d) : [...prev, d])
    setPage(1)
  }
  const toggleTopic = (t: string) => {
    setSelTopics(prev => prev.includes(t) ? prev.filter(x => x !== t) : [...prev, t])
    setPage(1)
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      {/* Stats banner */}
      {stats && (
        <div className="grid grid-cols-4 gap-3 mb-6">
          {[
            { label: 'Total', value: stats.total_problems, icon: '📚', color: 'text-[#58a6ff]' },
            { label: 'Easy',   value: stats.by_difficulty.Easy   ?? 0, icon: '✅', color: 'text-[#3fb950]' },
            { label: 'Medium', value: stats.by_difficulty.Medium ?? 0, icon: '⚡', color: 'text-[#d29922]' },
            { label: 'Hard',   value: stats.by_difficulty.Hard   ?? 0, icon: '🔥', color: 'text-[#f85149]' },
          ].map(s => (
            <motion.div
              key={s.label}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 flex items-center gap-3"
            >
              <span className="text-2xl">{s.icon}</span>
              <div>
                <div className={`text-xl font-bold ${s.color}`}>{s.value.toLocaleString()}</div>
                <div className="text-xs text-[#8b949e]">{s.label}</div>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      <div className="flex gap-6">
        {/* Sidebar */}
        <aside className="w-56 shrink-0 space-y-4">
          {/* Difficulty */}
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4">
            <h3 className="text-sm font-semibold text-[#8b949e] mb-3 uppercase tracking-wider">Difficulty</h3>
            {(['Easy', 'Medium', 'Hard'] as const).map(d => (
              <label key={d} className="flex items-center justify-between cursor-pointer py-1.5 group">
                <div className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={difficulty.includes(d)}
                    onChange={() => toggleDiff(d)}
                    className="accent-[#58a6ff]"
                  />
                  <span className={cn('text-sm', {
                    Easy: 'text-[#3fb950]', Medium: 'text-[#d29922]', Hard: 'text-[#f85149]'
                  }[d])}>{d}</span>
                </div>
                <span className="text-xs text-[#8b949e] bg-[#0d1117] px-1.5 py-0.5 rounded">
                  {diffCounts[d] ?? '—'}
                </span>
              </label>
            ))}
          </div>

          {/* Topics */}
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 max-h-96 overflow-y-auto">
            <h3 className="text-sm font-semibold text-[#8b949e] mb-3 uppercase tracking-wider">Topics</h3>
            <div className="flex flex-wrap gap-1.5">
              {topics.slice(0, 40).map(t => (
                <button
                  key={t}
                  onClick={() => toggleTopic(t)}
                  className={cn(
                    'text-xs px-2 py-1 rounded-full border transition-all',
                    selTopics.includes(t)
                      ? 'bg-[#58a6ff]/20 border-[#58a6ff] text-[#58a6ff]'
                      : 'border-[#30363d] text-[#8b949e] hover:border-[#58a6ff] hover:text-[#c9d1d9]'
                  )}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>
        </aside>

        {/* Main content */}
        <div className="flex-1 min-w-0">
          {/* Search + Sort */}
          <div className="flex gap-3 mb-4">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#8b949e]" />
              <input
                value={search}
                onChange={e => setSearch(e.target.value)}
                placeholder="Search problems..."
                className="w-full bg-[#161b22] border border-[#30363d] rounded-lg pl-9 pr-4 py-2.5 text-sm focus:outline-none focus:border-[#58a6ff] text-[#c9d1d9] placeholder:text-[#8b949e]"
              />
            </div>
            <select
              value={sortBy}
              onChange={e => { setSortBy(e.target.value); setPage(1) }}
              className="bg-[#161b22] border border-[#30363d] rounded-lg px-3 py-2.5 text-sm text-[#c9d1d9] focus:outline-none focus:border-[#58a6ff]"
            >
              <option value="id">Default</option>
              <option value="difficulty">Difficulty</option>
              <option value="acceptance">Acceptance</option>
              <option value="title">Title</option>
            </select>
          </div>

          {/* Active filters */}
          {(selTopics.length > 0 || difficulty.length > 0) && (
            <div className="flex flex-wrap gap-2 mb-3">
              {difficulty.map(d => (
                <span key={d} className="flex items-center gap-1 text-xs bg-[#30363d] px-2 py-1 rounded-full">
                  {d}
                  <button onClick={() => toggleDiff(d)} className="text-[#8b949e] hover:text-white ml-1">×</button>
                </span>
              ))}
              {selTopics.map(t => (
                <span key={t} className="flex items-center gap-1 text-xs bg-[#30363d] px-2 py-1 rounded-full">
                  {t}
                  <button onClick={() => toggleTopic(t)} className="text-[#8b949e] hover:text-white ml-1">×</button>
                </span>
              ))}
              <button
                onClick={() => { setDiff([]); setSelTopics([]); setPage(1) }}
                className="text-xs text-[#f85149] hover:underline"
              >
                Clear all
              </button>
            </div>
          )}

          {/* Table */}
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-[#30363d] text-[#8b949e] text-xs uppercase tracking-wider">
                  <th className="px-4 py-3 text-left w-16">#</th>
                  <th className="px-4 py-3 text-left">Title</th>
                  <th className="px-4 py-3 text-left w-28">Difficulty</th>
                  <th className="px-4 py-3 text-left">Topics</th>
                  <th className="px-4 py-3 text-right w-24">Acceptance</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={5} className="text-center py-20">
                    <Loader2 className="w-8 h-8 animate-spin text-[#58a6ff] mx-auto" />
                  </td></tr>
                ) : problems.length === 0 ? (
                  <tr><td colSpan={5} className="text-center py-20 text-[#8b949e]">
                    No problems found. Try different filters.
                  </td></tr>
                ) : problems.map((p, i) => (
                  <motion.tr
                    key={p.id}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: i * 0.02 }}
                    className="border-b border-[#30363d]/50 hover:bg-[#1c2128] transition-colors group"
                  >
                    <td className="px-4 py-3 text-[#8b949e] font-mono">{p.leetcode_id}</td>
                    <td className="px-4 py-3">
                      <Link
                        to={`/problem/${p.slug}`}
                        className="text-[#c9d1d9] hover:text-[#58a6ff] transition-colors font-medium"
                      >
                        {p.title}
                      </Link>
                    </td>
                    <td className="px-4 py-3">
                      <span className={cn('text-xs font-semibold px-2 py-1 rounded-full', difficultyColor(p.difficulty))}>
                        {p.difficulty}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1">
                        {(p.topics || []).slice(0, 3).map(t => (
                          <span key={t} className={cn('text-xs px-1.5 py-0.5 rounded', getTopicColor(t))}>
                            {t}
                          </span>
                        ))}
                        {(p.topics || []).length > 3 && (
                          <span className="text-xs text-[#8b949e]">+{p.topics.length - 3}</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-right text-[#8b949e] font-mono text-xs">
                      {formatAcceptance(p.acceptance_rate)}
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between mt-4 text-sm">
            <span className="text-[#8b949e]">
              Showing {((page - 1) * 20) + 1}–{Math.min(page * 20, total)} of {total.toLocaleString()} problems
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="p-1.5 rounded border border-[#30363d] text-[#8b949e] hover:border-[#58a6ff] hover:text-[#58a6ff] disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="text-[#c9d1d9]">{page} / {totalPages}</span>
              <button
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="p-1.5 rounded border border-[#30363d] text-[#8b949e] hover:border-[#58a6ff] hover:text-[#58a6ff] disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
