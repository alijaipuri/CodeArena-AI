import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export const difficultyColor = (d: string) => ({
  Easy: 'badge-easy',
  Medium: 'badge-medium',
  Hard: 'badge-hard',
}[d] ?? 'badge-easy')

export const formatAcceptance = (rate: number | null) =>
  rate ? `${rate.toFixed(1)}%` : '—'

export const topicColors: Record<string, string> = {
  Array: 'bg-blue-900/40 text-blue-300',
  String: 'bg-green-900/40 text-green-300',
  'Dynamic Programming': 'bg-purple-900/40 text-purple-300',
  Tree: 'bg-yellow-900/40 text-yellow-300',
  Graph: 'bg-red-900/40 text-red-300',
  'Binary Search': 'bg-cyan-900/40 text-cyan-300',
  'Hash Table': 'bg-orange-900/40 text-orange-300',
  Stack: 'bg-pink-900/40 text-pink-300',
  Queue: 'bg-indigo-900/40 text-indigo-300',
  Greedy: 'bg-teal-900/40 text-teal-300',
  Backtracking: 'bg-rose-900/40 text-rose-300',
  default: 'bg-gray-800/60 text-gray-300',
}

export const getTopicColor = (topic: string) =>
  topicColors[topic] ?? topicColors.default
