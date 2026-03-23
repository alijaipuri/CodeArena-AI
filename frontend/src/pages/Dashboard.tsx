import { useState, useEffect } from 'react'
import { fetchStats, explainConcept } from '../lib/api'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { Brain, Zap, Target, TrendingUp, BookOpen, Loader2 } from 'lucide-react'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

const DSA_CONCEPTS = ['Two Pointers', 'Sliding Window', 'Binary Search', 'Dynamic Programming', 'Graph DFS/BFS', 'Trie', 'Heap', 'Union Find']
const COLORS = ['#3fb950', '#d29922', '#f85149', '#58a6ff', '#bc8cff', '#ff7b72', '#ffa657', '#79c0ff']

export default function Dashboard() {
  const [stats, setStats]           = useState<any>(null)
  const [concept, setConcept]       = useState('')
  const [explanation, setExp]       = useState('')
  const [explaining, setExplaining] = useState(false)

  useEffect(() => { fetchStats().then(setStats).catch(() => {}) }, [])

  const handleExplain = async () => {
    if (!concept.trim()) return
    setExplaining(true)
    setExp('')
    try {
      const res = await explainConcept(concept)
      setExp(res.explanation)
    } catch { toast.error('AI explanation failed') }
    finally { setExplaining(false) }
  }

  const pieData = stats ? Object.entries(stats.by_difficulty).map(([name, value]) => ({ name, value })) : []
  const barData = stats ? Object.entries(stats.by_difficulty).map(([name, value]) => ({ name, count: value })) : []
  const diffColors: Record<string,string> = { Easy: '#3fb950', Medium: '#d29922', Hard: '#f85149' }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white mb-1">🧠 AI Dashboard</h1>
        <p className="text-[#8b949e] text-sm">Track your progress and learn DSA concepts with AI</p>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-3 gap-4">
          <div className="col-span-2 bg-[#161b22] border border-[#30363d] rounded-xl p-5">
            <h3 className="text-sm font-semibold text-[#8b949e] mb-4 uppercase">Problem Distribution</h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={barData}>
                <XAxis dataKey="name" stroke="#8b949e" tick={{ fontSize: 12 }} />
                <YAxis stroke="#8b949e" tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ background: '#161b22', border: '1px solid #30363d', color: '#c9d1d9' }} />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {barData.map((entry, i) => (
                    <Cell key={i} fill={diffColors[entry.name] || '#58a6ff'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-5">
            <h3 className="text-sm font-semibold text-[#8b949e] mb-4 uppercase">Breakdown</h3>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} dataKey="value">
                  {pieData.map((entry, i) => (
                    <Cell key={i} fill={diffColors[entry.name] || COLORS[i]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: '#161b22', border: '1px solid #30363d', color: '#c9d1d9' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* AI Concept Explainer */}
      <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6">
        <div className="flex items-center gap-2 mb-4">
          <Brain className="w-5 h-5 text-[#58a6ff]" />
          <h2 className="text-lg font-semibold text-white">AI Concept Explainer</h2>
        </div>
        <p className="text-[#8b949e] text-sm mb-4">Ask AI to explain any DSA concept with examples and visualizations</p>

        <div className="flex flex-wrap gap-2 mb-4">
          {DSA_CONCEPTS.map(c => (
            <button
              key={c}
              onClick={() => setConcept(c)}
              className={`text-xs px-3 py-1.5 rounded-full border transition-all
                ${concept === c ? 'border-[#58a6ff] bg-[#58a6ff]/15 text-[#58a6ff]' : 'border-[#30363d] text-[#8b949e] hover:border-[#58a6ff]'}`}
            >
              {c}
            </button>
          ))}
        </div>

        <div className="flex gap-3 mb-4">
          <input
            value={concept}
            onChange={e => setConcept(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleExplain()}
            placeholder="Type any DSA concept (e.g., Dijkstra, DP, Segment Tree...)"
            className="flex-1 bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2.5 text-sm text-[#c9d1d9] placeholder:text-[#8b949e] focus:outline-none focus:border-[#58a6ff]"
          />
          <button
            onClick={handleExplain}
            disabled={explaining || !concept.trim()}
            className="flex items-center gap-2 bg-[#58a6ff] text-[#0d1117] font-semibold px-5 py-2.5 rounded-lg hover:bg-[#79b8ff] disabled:opacity-50 transition-colors"
          >
            {explaining ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
            {explaining ? 'Explaining...' : 'Explain'}
          </button>
        </div>

        {explanation && (
          <div className="bg-[#0d1117] border border-[#30363d] rounded-lg p-4">
            <ReactMarkdown className="prose prose-invert prose-sm max-w-none text-[#c9d1d9]">
              {explanation}
            </ReactMarkdown>
          </div>
        )}
      </div>
    </div>
  )
}
