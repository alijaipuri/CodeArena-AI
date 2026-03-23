import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { fetchProblem, runCode, getHint, reviewCode } from '../lib/api'
import { difficultyColor, cn } from '../lib/utils'
import {
  Play, Send, Lightbulb, Code2, MessageSquare,
  ArrowLeft, Loader2, CheckCircle, XCircle, Brain
} from 'lucide-react'
import toast from 'react-hot-toast'

const DEFAULT_CODE: Record<string, string> = {
  python: '# Write your solution here\nclass Solution:\n    def solve(self, nums):\n        pass\n',
  javascript: '// Write your solution here\nvar solve = function(nums) {\n    \n};\n',
  cpp: '// Write your solution here\nclass Solution {\npublic:\n    void solve() {\n        \n    }\n};\n',
  java: '// Write your solution here\nclass Solution {\n    public void solve() {\n        \n    }\n}\n',
}

export default function ProblemDetail() {
  const { slug } = useParams<{ slug: string }>()
  const [problem, setProblem]   = useState<any>(null)
  const [code, setCode]         = useState(DEFAULT_CODE.python)
  const [lang, setLang]         = useState('python')
  const [output, setOutput]     = useState<any>(null)
  const [running, setRunning]   = useState(false)
  const [activeTab, setTab]     = useState<'description' | 'ai'>('description')
  const [aiMessages, setAiMessages] = useState<{role: string; content: string}[]>([])
  const [aiInput, setAiInput]   = useState('')
  const [aiLoading, setAiLoading] = useState(false)
  const [hintLevel, setHintLevel] = useState(1)

  useEffect(() => {
    if (!slug) return
    fetchProblem(slug).then(setProblem).catch(() => toast.error('Problem not found'))
  }, [slug])

  const handleRun = async () => {
    setRunning(true)
    try {
      const result = await runCode({ code, language: lang })
      setOutput(result)
    } catch {
      toast.error('Execution failed')
    } finally {
      setRunning(false)
    }
  }

  const handleHint = async () => {
    if (!problem) return
    setAiLoading(true)
    setTab('ai')
    try {
      const res = await getHint({
        problem_slug: slug,
        user_code: code,
        conversation_history: aiMessages,
        hint_level: hintLevel,
      })
      setAiMessages(prev => [
        ...prev,
        { role: 'user', content: `[Hint request - Level ${hintLevel}]` },
        { role: 'assistant', content: res.hint },
      ])
      setHintLevel(h => Math.min(3, h + 1))
    } catch {
      toast.error('AI hint failed')
    } finally {
      setAiLoading(false)
    }
  }

  const handleReview = async () => {
    if (!problem) return
    setAiLoading(true)
    setTab('ai')
    try {
      const res = await reviewCode({ problem_slug: slug, user_code: code, language: lang })
      setAiMessages(prev => [
        ...prev,
        { role: 'user', content: 'Review my code' },
        { role: 'assistant', content: res.review },
      ])
    } catch {
      toast.error('AI review failed')
    } finally {
      setAiLoading(false)
    }
  }

  const handleAiChat = async () => {
    if (!aiInput.trim()) return
    const msg = aiInput.trim()
    setAiInput('')
    setAiMessages(prev => [...prev, { role: 'user', content: msg }])
    setAiLoading(true)
    try {
      const res = await getHint({
        problem_slug: slug,
        user_code: code,
        conversation_history: [...aiMessages, { role: 'user', content: msg }],
        hint_level: 1,
      })
      setAiMessages(prev => [...prev, { role: 'assistant', content: res.hint }])
    } catch {
      toast.error('AI failed')
    } finally {
      setAiLoading(false)
    }
  }

  if (!problem) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-10 h-10 animate-spin text-[#58a6ff]" />
    </div>
  )

  return (
    <div className="h-[calc(100vh-56px)] flex flex-col">
      {/* Top bar */}
      <div className="border-b border-[#30363d] bg-[#161b22] px-4 py-2 flex items-center gap-4">
        <Link to="/" className="text-[#8b949e] hover:text-[#c9d1d9]">
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <h1 className="text-sm font-semibold text-[#c9d1d9]">{problem.title}</h1>
        <span className={cn('text-xs font-semibold px-2 py-0.5 rounded-full', difficultyColor(problem.difficulty))}>
          {problem.difficulty}
        </span>
        <div className="ml-auto flex items-center gap-2">
          <select
            value={lang}
            onChange={e => { setLang(e.target.value); setCode(DEFAULT_CODE[e.target.value] || '') }}
            className="bg-[#0d1117] border border-[#30363d] text-[#c9d1d9] text-xs rounded px-2 py-1 focus:outline-none"
          >
            {['python','javascript','cpp','java'].map(l => <option key={l} value={l}>{l}</option>)}
          </select>
        </div>
      </div>

      {/* Split layout */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left: Problem + AI */}
        <div className="w-[45%] border-r border-[#30363d] flex flex-col">
          <div className="flex border-b border-[#30363d]">
            {(['description', 'ai'] as const).map(tab => (
              <button
                key={tab}
                onClick={() => setTab(tab)}
                className={cn('px-4 py-2 text-sm capitalize transition-colors',
                  activeTab === tab
                    ? 'border-b-2 border-[#58a6ff] text-[#58a6ff]'
                    : 'text-[#8b949e] hover:text-[#c9d1d9]'
                )}
              >
                {tab === 'ai' ? '🤖 AI Tutor' : '📋 Description'}
              </button>
            ))}
          </div>

          <div className="flex-1 overflow-y-auto p-4">
            {activeTab === 'description' ? (
              <div className="prose prose-invert prose-sm max-w-none">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {problem.description || '*No description available.*'}
                </ReactMarkdown>
                {problem.hints?.length > 0 && (
                  <details className="mt-4 border border-[#30363d] rounded p-3">
                    <summary className="cursor-pointer text-[#d29922] text-sm font-medium">💡 Hints</summary>
                    <ul className="mt-2 space-y-1">
                      {problem.hints.map((h: string, i: number) => (
                        <li key={i} className="text-sm text-[#8b949e]">{h}</li>
                      ))}
                    </ul>
                  </details>
                )}
              </div>
            ) : (
              <div className="flex flex-col h-full">
                <div className="flex gap-2 mb-3">
                  <button
                    onClick={handleHint}
                    className="flex items-center gap-1.5 text-xs bg-[#d29922]/15 text-[#d29922] border border-[#d29922]/30 px-3 py-1.5 rounded-lg hover:bg-[#d29922]/25 transition-colors"
                  >
                    <Lightbulb className="w-3.5 h-3.5" /> Hint (Level {hintLevel})
                  </button>
                  <button
                    onClick={handleReview}
                    className="flex items-center gap-1.5 text-xs bg-[#58a6ff]/15 text-[#58a6ff] border border-[#58a6ff]/30 px-3 py-1.5 rounded-lg hover:bg-[#58a6ff]/25 transition-colors"
                  >
                    <Brain className="w-3.5 h-3.5" /> Review Code
                  </button>
                </div>

                <div className="flex-1 overflow-y-auto space-y-3 mb-3">
                  {aiMessages.length === 0 && (
                    <div className="text-center text-[#8b949e] text-sm py-8">
                      <Brain className="w-8 h-8 mx-auto mb-2 text-[#58a6ff]" />
                      <p>Ask for a hint or have your code reviewed!</p>
                    </div>
                  )}
                  {aiMessages.map((m, i) => (
                    <div
                      key={i}
                      className={cn('rounded-lg p-3 text-sm', m.role === 'user'
                        ? 'bg-[#58a6ff]/10 border border-[#58a6ff]/20 ml-4'
                        : 'bg-[#161b22] border border-[#30363d]'
                      )}
                    >
                      <div className="text-xs text-[#8b949e] mb-1">
                        {m.role === 'user' ? '👤 You' : '🤖 AI Tutor'}
                      </div>
                      <ReactMarkdown remarkPlugins={[remarkGfm]} className="prose prose-invert prose-xs max-w-none">
                        {m.content}
                      </ReactMarkdown>
                    </div>
                  ))}
                  {aiLoading && (
                    <div className="flex items-center gap-2 text-[#8b949e] text-sm">
                      <Loader2 className="w-4 h-4 animate-spin" /> AI is thinking...
                    </div>
                  )}
                </div>

                <div className="flex gap-2">
                  <input
                    value={aiInput}
                    onChange={e => setAiInput(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && handleAiChat()}
                    placeholder="Ask the AI tutor..."
                    className="flex-1 bg-[#0d1117] border border-[#30363d] rounded-lg px-3 py-2 text-sm text-[#c9d1d9] placeholder:text-[#8b949e] focus:outline-none focus:border-[#58a6ff]"
                  />
                  <button
                    onClick={handleAiChat}
                    className="bg-[#58a6ff] text-[#0d1117] px-3 py-2 rounded-lg hover:bg-[#79b8ff] transition-colors"
                  >
                    <Send className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Right: Editor + Output */}
        <div className="flex-1 flex flex-col">
          <div className="flex-1 overflow-hidden">
            <Editor
              height="100%"
              language={lang === 'cpp' ? 'cpp' : lang}
              value={code}
              onChange={v => setCode(v || '')}
              theme="vs-dark"
              options={{
                fontSize: 14,
                fontFamily: 'JetBrains Mono, Fira Code, monospace',
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                lineNumbers: 'on',
                automaticLayout: true,
                tabSize: 4,
                wordWrap: 'on',
                suggest: { showKeywords: true },
              }}
            />
          </div>

          {/* Output panel */}
          <div className="border-t border-[#30363d] bg-[#0d1117]" style={{ height: '180px' }}>
            <div className="flex items-center gap-2 px-4 py-2 border-b border-[#30363d]">
              <span className="text-xs text-[#8b949e] font-semibold uppercase">Output</span>
              {output && (
                <span className={cn('text-xs px-2 py-0.5 rounded-full font-semibold',
                  output.status === 'success' ? 'badge-easy' : 'badge-hard'
                )}>
                  {output.status}
                </span>
              )}
              {output?.runtime_ms && (
                <span className="text-xs text-[#8b949e] ml-auto">{output.runtime_ms}ms</span>
              )}
              <div className="ml-auto flex gap-2">
                <button
                  onClick={handleRun}
                  disabled={running}
                  className="flex items-center gap-1.5 text-xs bg-[#3fb950]/15 text-[#3fb950] border border-[#3fb950]/30 px-3 py-1.5 rounded-lg hover:bg-[#3fb950]/25 disabled:opacity-50 transition-colors"
                >
                  {running ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
                  {running ? 'Running...' : 'Run'}
                </button>
              </div>
            </div>
            <div className="p-3 font-mono text-xs overflow-y-auto h-[calc(180px-40px)]">
              {output ? (
                <div>
                  {output.output && <pre className="text-[#3fb950] whitespace-pre-wrap">{output.output}</pre>}
                  {output.error  && <pre className="text-[#f85149] whitespace-pre-wrap">{output.error}</pre>}
                  {!output.output && !output.error && (
                    <span className="text-[#8b949e]">No output</span>
                  )}
                </div>
              ) : (
                <span className="text-[#8b949e]">Run your code to see output here...</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
