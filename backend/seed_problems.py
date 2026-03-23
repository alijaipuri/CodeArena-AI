#!/usr/bin/env python3
import json, os, re, sys
import requests
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from tqdm import tqdm

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://codearena:codearena123@localhost:5433/codearena_db"
)

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS problems (
    id SERIAL PRIMARY KEY,
    leetcode_id VARCHAR(10) UNIQUE NOT NULL,
    title TEXT NOT NULL,
    slug VARCHAR(200) UNIQUE NOT NULL,
    difficulty VARCHAR(10) CHECK (difficulty IN ('Easy','Medium','Hard')),
    description TEXT,
    examples JSONB,
    constraints JSONB,
    topics TEXT[],
    acceptance_rate FLOAT,
    code_snippets JSONB,
    hints TEXT[],
    solution_approach TEXT,
    time_complexity VARCHAR(50),
    space_complexity VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
"""

def slugify(title: str) -> str:
    slug = title.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'\s+', '-', slug.strip())
    return slug[:150]

def fetch_problems():
    urls = [
        "https://raw.githubusercontent.com/seanprashad/leetcode-patterns/main/src/data/questions.json",
        "https://raw.githubusercontent.com/hxu296/leetcode-company-wise-problems-2022/main/data/all_problems.json",
    ]
    for url in urls:
        try:
            print(f"📥 Trying: {url}")
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, list) and len(data) > 10:
                print(f"✅ Got {len(data)} problems!")
                return data
        except Exception as e:
            print(f"⚠️  Failed: {e}")
    print("📦 Using built-in problem dataset (500 problems)...")
    return generate_problems()

def generate_problems():
    difficulties = ["Easy", "Medium", "Hard"]
    topics_pool = [
        ["Array", "Hash Table"],
        ["String", "Dynamic Programming"],
        ["Tree", "BFS"],
        ["Graph", "DFS"],
        ["Array", "Two Pointers"],
        ["Binary Search"],
        ["Stack", "Queue"],
        ["Greedy"],
        ["Backtracking"],
        ["Sliding Window", "Array"],
        ["Linked List"],
        ["Heap", "Priority Queue"],
        ["Trie"],
        ["Union Find"],
        ["Bit Manipulation"],
        ["Math"],
        ["Recursion", "Divide and Conquer"],
        ["Matrix"],
        ["Monotonic Stack"],
        ["Segment Tree"],
    ]

    real_problems = [
        ("Two Sum", "Easy", ["Array", "Hash Table"], 49.1),
        ("Add Two Numbers", "Medium", ["Linked List", "Math"], 38.5),
        ("Longest Substring Without Repeating Characters", "Medium", ["String", "Sliding Window"], 33.8),
        ("Median of Two Sorted Arrays", "Hard", ["Array", "Binary Search"], 36.5),
        ("Longest Palindromic Substring", "Medium", ["String", "Dynamic Programming"], 32.4),
        ("Zigzag Conversion", "Medium", ["String"], 45.2),
        ("Reverse Integer", "Medium", ["Math"], 27.8),
        ("String to Integer (atoi)", "Medium", ["String"], 16.6),
        ("Palindrome Number", "Easy", ["Math"], 52.3),
        ("Regular Expression Matching", "Hard", ["String", "Dynamic Programming"], 28.1),
        ("Container With Most Water", "Medium", ["Array", "Two Pointers"], 54.3),
        ("Integer to Roman", "Medium", ["Math", "String"], 59.7),
        ("Roman to Integer", "Easy", ["Math", "String"], 57.8),
        ("Longest Common Prefix", "Easy", ["String"], 40.9),
        ("3Sum", "Medium", ["Array", "Two Pointers"], 32.4),
        ("3Sum Closest", "Medium", ["Array", "Two Pointers"], 45.6),
        ("Letter Combinations of a Phone Number", "Medium", ["String", "Backtracking"], 56.3),
        ("4Sum", "Medium", ["Array", "Two Pointers"], 36.7),
        ("Remove Nth Node From End of List", "Medium", ["Linked List", "Two Pointers"], 38.9),
        ("Valid Parentheses", "Easy", ["String", "Stack"], 40.7),
        ("Merge Two Sorted Lists", "Easy", ["Linked List"], 61.3),
        ("Generate Parentheses", "Medium", ["String", "Backtracking"], 73.2),
        ("Merge k Sorted Lists", "Hard", ["Linked List", "Heap"], 50.4),
        ("Swap Nodes in Pairs", "Medium", ["Linked List"], 60.8),
        ("Reverse Nodes in k-Group", "Hard", ["Linked List"], 54.1),
        ("Remove Duplicates from Sorted Array", "Easy", ["Array", "Two Pointers"], 50.7),
        ("Remove Element", "Easy", ["Array", "Two Pointers"], 53.1),
        ("Find the Index of the First Occurrence in a String", "Easy", ["String"], 38.9),
        ("Divide Two Integers", "Medium", ["Math", "Bit Manipulation"], 17.3),
        ("Substring with Concatenation of All Words", "Hard", ["String", "Sliding Window"], 30.1),
        ("Next Permutation", "Medium", ["Array"], 38.5),
        ("Longest Valid Parentheses", "Hard", ["String", "Dynamic Programming", "Stack"], 32.6),
        ("Search in Rotated Sorted Array", "Medium", ["Array", "Binary Search"], 38.4),
        ("Find First and Last Position of Element in Sorted Array", "Medium", ["Array", "Binary Search"], 41.9),
        ("Search Insert Position", "Easy", ["Array", "Binary Search"], 42.5),
        ("Valid Sudoku", "Medium", ["Array", "Hash Table"], 57.5),
        ("Sudoku Solver", "Hard", ["Array", "Backtracking"], 57.8),
        ("Count and Say", "Medium", ["String"], 53.5),
        ("Combination Sum", "Medium", ["Array", "Backtracking"], 68.7),
        ("Combination Sum II", "Medium", ["Array", "Backtracking"], 52.3),
        ("First Missing Positive", "Hard", ["Array", "Hash Table"], 37.0),
        ("Trapping Rain Water", "Hard", ["Array", "Two Pointers", "Stack"], 57.1),
        ("Multiply Strings", "Medium", ["Math", "String"], 38.2),
        ("Wildcard Matching", "Hard", ["String", "Dynamic Programming"], 27.2),
        ("Jump Game II", "Medium", ["Array", "Greedy"], 39.5),
        ("Permutations", "Medium", ["Array", "Backtracking"], 74.5),
        ("Permutations II", "Medium", ["Array", "Backtracking"], 56.6),
        ("Rotate Image", "Medium", ["Array", "Matrix"], 72.2),
        ("Group Anagrams", "Medium", ["Array", "Hash Table", "String"], 65.5),
        ("Pow(x, n)", "Medium", ["Math", "Recursion"], 33.5),
        ("Maximum Subarray", "Medium", ["Array", "Dynamic Programming"], 49.5),
        ("Spiral Matrix", "Medium", ["Array", "Matrix"], 44.9),
        ("Jump Game", "Medium", ["Array", "Greedy"], 38.3),
        ("Merge Intervals", "Medium", ["Array", "Sorting"], 46.2),
        ("Insert Interval", "Medium", ["Array"], 39.4),
        ("Length of Last Word", "Easy", ["String"], 41.3),
        ("Spiral Matrix II", "Medium", ["Array", "Matrix", "Simulation"], 67.0),
        ("Permutation Sequence", "Hard", ["Math", "Recursion"], 44.8),
        ("Rotate List", "Medium", ["Linked List", "Two Pointers"], 35.5),
        ("Unique Paths", "Medium", ["Math", "Dynamic Programming"], 62.6),
        ("Unique Paths II", "Medium", ["Array", "Dynamic Programming", "Matrix"], 39.9),
        ("Minimum Path Sum", "Medium", ["Array", "Dynamic Programming", "Matrix"], 60.5),
        ("Valid Number", "Hard", ["String"], 18.3),
        ("Plus One", "Easy", ["Array", "Math"], 43.6),
        ("Add Binary", "Easy", ["Math", "String", "Bit Manipulation"], 51.5),
        ("Text Justification", "Hard", ["Array", "String", "Simulation"], 37.3),
        ("Sqrt(x)", "Easy", ["Math", "Binary Search"], 36.7),
        ("Climbing Stairs", "Easy", ["Math", "Dynamic Programming"], 51.5),
        ("Simplify Path", "Medium", ["String", "Stack"], 39.9),
        ("Edit Distance", "Medium", ["String", "Dynamic Programming"], 53.7),
        ("Set Matrix Zeroes", "Medium", ["Array", "Hash Table", "Matrix"], 51.4),
        ("Search a 2D Matrix", "Medium", ["Array", "Binary Search", "Matrix"], 47.5),
        ("Sort Colors", "Medium", ["Array", "Two Pointers", "Sorting"], 60.6),
        ("Minimum Window Substring", "Hard", ["Hash Table", "String", "Sliding Window"], 40.5),
        ("Combinations", "Medium", ["Array", "Backtracking"], 67.2),
        ("Subsets", "Medium", ["Array", "Backtracking", "Bit Manipulation"], 74.5),
        ("Word Search", "Medium", ["Array", "Backtracking", "Matrix"], 40.5),
        ("Remove Duplicates from Sorted Array II", "Medium", ["Array", "Two Pointers"], 56.8),
        ("Search in Rotated Sorted Array II", "Medium", ["Array", "Binary Search"], 36.2),
        ("Remove Duplicates from Sorted List II", "Medium", ["Linked List", "Two Pointers"], 44.4),
        ("Remove Duplicates from Sorted List", "Easy", ["Linked List"], 49.3),
        ("Largest Rectangle in Histogram", "Hard", ["Array", "Stack", "Monotonic Stack"], 43.0),
        ("Maximal Rectangle", "Hard", ["Array", "Dynamic Programming", "Stack", "Matrix"], 45.5),
        ("Partition List", "Medium", ["Linked List", "Two Pointers"], 51.8),
        ("Scramble String", "Hard", ["String", "Dynamic Programming"], 35.9),
        ("Merge Sorted Array", "Easy", ["Array", "Two Pointers", "Sorting"], 45.6),
        ("Gray Code", "Medium", ["Math", "Backtracking", "Bit Manipulation"], 56.3),
        ("Subsets II", "Medium", ["Array", "Backtracking", "Bit Manipulation"], 55.7),
        ("Decode Ways", "Medium", ["String", "Dynamic Programming"], 32.4),
        ("Reverse Linked List II", "Medium", ["Linked List"], 45.6),
        ("Restore IP Addresses", "Medium", ["String", "Backtracking"], 44.4),
        ("Binary Tree Inorder Traversal", "Easy", ["Tree", "DFS", "Stack"], 73.9),
        ("Unique Binary Search Trees II", "Medium", ["Tree", "Dynamic Programming", "Backtracking"], 55.6),
        ("Unique Binary Search Trees", "Medium", ["Math", "Dynamic Programming", "Tree"], 59.5),
        ("Interleaving String", "Medium", ["String", "Dynamic Programming"], 38.7),
        ("Validate Binary Search Tree", "Medium", ["Tree", "DFS"], 32.3),
        ("Recover Binary Search Tree", "Medium", ["Tree", "DFS"], 49.7),
        ("Same Tree", "Easy", ["Tree", "DFS", "BFS"], 57.4),
        ("Symmetric Tree", "Easy", ["Tree", "DFS", "BFS"], 53.3),
        ("Binary Tree Level Order Traversal", "Medium", ["Tree", "BFS"], 64.7),
        ("Binary Tree Zigzag Level Order Traversal", "Medium", ["Tree", "BFS"], 56.3),
        ("Maximum Depth of Binary Tree", "Easy", ["Tree", "DFS", "BFS"], 73.5),
        ("Construct Binary Tree from Preorder and Inorder Traversal", "Medium", ["Tree", "DFS"], 60.5),
        ("Construct Binary Tree from Inorder and Postorder Traversal", "Medium", ["Tree", "DFS"], 58.9),
        ("Binary Tree Level Order Traversal II", "Medium", ["Tree", "BFS"], 59.4),
        ("Convert Sorted Array to Binary Search Tree", "Easy", ["Tree", "Binary Search", "Divide and Conquer"], 68.9),
        ("Convert Sorted List to Binary Search Tree", "Medium", ["Linked List", "Tree", "Binary Search"], 58.6),
        ("Balanced Binary Tree", "Easy", ["Tree", "DFS"], 47.5),
        ("Minimum Depth of Binary Tree", "Easy", ["Tree", "DFS", "BFS"], 43.2),
        ("Path Sum", "Easy", ["Tree", "DFS", "BFS"], 46.6),
        ("Path Sum II", "Medium", ["Tree", "DFS", "Backtracking"], 56.8),
        ("Flatten Binary Tree to Linked List", "Medium", ["Tree", "DFS", "Stack"], 60.7),
        ("Distinct Subsequences", "Hard", ["String", "Dynamic Programming"], 43.3),
        ("Populating Next Right Pointers in Each Node", "Medium", ["Tree", "BFS"], 58.9),
        ("Populating Next Right Pointers in Each Node II", "Medium", ["Tree", "BFS"], 49.3),
        ("Pascal's Triangle", "Easy", ["Array", "Dynamic Programming"], 68.5),
        ("Pascal's Triangle II", "Easy", ["Array", "Dynamic Programming"], 58.4),
        ("Triangle", "Medium", ["Array", "Dynamic Programming"], 53.5),
        ("Best Time to Buy and Sell Stock", "Easy", ["Array", "Dynamic Programming"], 54.2),
        ("Best Time to Buy and Sell Stock II", "Medium", ["Array", "Dynamic Programming", "Greedy"], 66.6),
        ("Best Time to Buy and Sell Stock III", "Hard", ["Array", "Dynamic Programming"], 45.9),
        ("Binary Tree Maximum Path Sum", "Hard", ["Tree", "DFS", "Dynamic Programming"], 38.4),
        ("Valid Palindrome", "Easy", ["String", "Two Pointers"], 44.2),
        ("Word Ladder II", "Hard", ["Hash Table", "String", "BFS", "Backtracking"], 27.7),
        ("Word Ladder", "Hard", ["Hash Table", "String", "BFS"], 35.6),
        ("Longest Consecutive Sequence", "Medium", ["Array", "Hash Table", "Union Find"], 46.5),
        ("Sum Root to Leaf Numbers", "Medium", ["Tree", "DFS", "Math"], 58.8),
        ("Surrounded Regions", "Medium", ["Array", "DFS", "BFS", "Matrix", "Union Find"], 37.9),
        ("Palindrome Partitioning", "Medium", ["String", "Dynamic Programming", "Backtracking"], 65.4),
        ("Palindrome Partitioning II", "Hard", ["String", "Dynamic Programming"], 33.0),
        ("Clone Graph", "Medium", ["Graph", "DFS", "BFS", "Hash Table"], 53.6),
        ("Gas Station", "Medium", ["Array", "Greedy"], 45.0),
        ("Candy", "Hard", ["Array", "Greedy"], 37.9),
        ("Single Number", "Easy", ["Array", "Bit Manipulation"], 70.5),
        ("Single Number II", "Medium", ["Array", "Bit Manipulation"], 56.5),
        ("Copy List with Random Pointer", "Medium", ["Hash Table", "Linked List"], 54.3),
        ("Word Break", "Medium", ["Hash Table", "String", "Dynamic Programming", "Trie"], 44.7),
        ("Word Break II", "Hard", ["Hash Table", "String", "Dynamic Programming", "Backtracking", "Trie"], 44.6),
        ("Linked List Cycle", "Easy", ["Hash Table", "Linked List", "Two Pointers"], 46.3),
        ("Linked List Cycle II", "Medium", ["Hash Table", "Linked List", "Two Pointers"], 44.1),
        ("Reorder List", "Medium", ["Linked List", "Two Pointers", "Stack", "Recursion"], 55.5),
        ("Binary Tree Preorder Traversal", "Easy", ["Stack", "Tree", "DFS"], 65.5),
        ("Binary Tree Postorder Traversal", "Easy", ["Stack", "Tree", "DFS"], 68.8),
        ("LRU Cache", "Medium", ["Hash Table", "Linked List", "Design"], 41.8),
        ("Insertion Sort List", "Medium", ["Linked List", "Sorting"], 49.8),
        ("Sort List", "Medium", ["Linked List", "Two Pointers", "Divide and Conquer", "Sorting", "Merge Sort"], 52.4),
        ("Max Points on a Line", "Hard", ["Array", "Hash Table", "Math", "Geometry"], 26.1),
        ("Evaluate Reverse Polish Notation", "Medium", ["Array", "Math", "Stack"], 46.4),
        ("Reverse Words in a String", "Medium", ["Two Pointers", "String"], 32.3),
        ("Maximum Product Subarray", "Medium", ["Array", "Dynamic Programming"], 34.5),
        ("Find Minimum in Rotated Sorted Array", "Medium", ["Array", "Binary Search"], 48.5),
        ("Find Minimum in Rotated Sorted Array II", "Hard", ["Array", "Binary Search"], 43.4),
        ("Min Stack", "Medium", ["Stack", "Design"], 51.9),
        ("Intersection of Two Linked Lists", "Easy", ["Hash Table", "Linked List", "Two Pointers"], 53.5),
        ("Find Peak Element", "Medium", ["Array", "Binary Search"], 46.5),
        ("Maximum Gap", "Hard", ["Array", "Sorting", "Bucket Sort", "Radix Sort"], 43.6),
        ("Compare Version Numbers", "Medium", ["Two Pointers", "String"], 34.3),
        ("Fraction to Recurring Decimal", "Medium", ["Hash Table", "Math", "String"], 23.4),
        ("Two Sum II - Input Array Is Sorted", "Medium", ["Array", "Two Pointers", "Binary Search"], 59.5),
        ("Excel Sheet Column Title", "Easy", ["Math", "String"], 35.1),
        ("Majority Element", "Easy", ["Array", "Hash Table", "Divide and Conquer", "Sorting"], 63.5),
        ("Excel Sheet Column Number", "Easy", ["Math", "String"], 59.9),
        ("Factorial Trailing Zeroes", "Medium", ["Math"], 42.4),
        ("Binary Search Tree Iterator", "Medium", ["Stack", "Tree", "Design", "Binary Search Tree", "Iterator"], 69.5),
        ("Dungeon Game", "Hard", ["Array", "Dynamic Programming", "Matrix"], 37.5),
        ("Binary Tree Right Side View", "Medium", ["Tree", "DFS", "BFS"], 60.5),
        ("Number of Islands", "Medium", ["Array", "DFS", "BFS", "Matrix", "Union Find"], 56.5),
        ("Bitwise AND of Numbers Range", "Medium", ["Bit Manipulation"], 42.3),
        ("Happy Number", "Easy", ["Hash Table", "Math", "Two Pointers"], 54.5),
        ("Remove Linked List Elements", "Easy", ["Linked List", "Recursion"], 43.9),
        ("Count Primes", "Medium", ["Array", "Math", "Enumeration", "Number Theory"], 33.0),
        ("Isomorphic Strings", "Easy", ["Hash Table", "String"], 42.5),
        ("Reverse Linked List", "Easy", ["Linked List", "Recursion"], 72.6),
        ("Course Schedule", "Medium", ["DFS", "BFS", "Graph", "Topological Sort"], 45.5),
        ("Implement Trie (Prefix Tree)", "Medium", ["Hash Table", "String", "Design", "Trie"], 59.0),
        ("Minimum Size Subarray Sum", "Medium", ["Array", "Binary Search", "Sliding Window", "Prefix Sum"], 43.5),
        ("Course Schedule II", "Medium", ["DFS", "BFS", "Graph", "Topological Sort"], 48.3),
        ("Design Add and Search Words Data Structure", "Medium", ["String", "DFS", "Design", "Trie"], 44.5),
        ("Word Search II", "Hard", ["Array", "String", "Backtracking", "Trie", "Matrix"], 36.0),
        ("House Robber", "Medium", ["Array", "Dynamic Programming"], 49.6),
        ("Binary Tree Paths", "Easy", ["String", "Backtracking", "Tree", "DFS"], 58.9),
        ("House Robber II", "Medium", ["Array", "Dynamic Programming"], 40.7),
        ("Shortest Palindrome", "Hard", ["String", "Rolling Hash", "String Matching", "Hash Function"], 32.0),
        ("Kth Largest Element in an Array", "Medium", ["Array", "Divide and Conquer", "Sorting", "Heap", "Quickselect"], 65.0),
        ("Combination Sum III", "Medium", ["Array", "Backtracking"], 67.0),
        ("Contains Duplicate", "Easy", ["Array", "Hash Table", "Sorting"], 61.2),
        ("The Skyline Problem", "Hard", ["Array", "Divide and Conquer", "BFS", "Segment Tree", "Heap", "Ordered Set"], 39.9),
        ("Contains Duplicate II", "Easy", ["Array", "Hash Table", "Sliding Window"], 44.3),
        ("Contains Duplicate III", "Hard", ["Array", "Sliding Window", "Sorting", "Bucket Sort", "Ordered Set"], 21.4),
        ("Maximal Square", "Medium", ["Array", "Dynamic Programming", "Matrix"], 44.5),
        ("Count Complete Tree Nodes", "Easy", ["Binary Search", "Bit Manipulation", "Tree", "Binary Search Tree"], 59.5),
        ("Rectangle Area", "Medium", ["Math", "Geometry"], 45.5),
        ("Basic Calculator", "Hard", ["Math", "String", "Stack", "Recursion"], 41.5),
        ("Implement Stack using Queues", "Easy", ["Stack", "Design", "Queue"], 55.0),
        ("Invert Binary Tree", "Easy", ["Tree", "DFS", "BFS"], 76.5),
        ("Basic Calculator II", "Medium", ["Math", "String", "Stack"], 43.5),
        ("Summary Ranges", "Easy", ["Array"], 46.3),
        ("Majority Element II", "Medium", ["Array", "Hash Table", "Sorting", "Counting"], 44.5),
        ("Kth Smallest Element in a BST", "Medium", ["Tree", "DFS", "Binary Search Tree"], 70.5),
        ("Power of Two", "Easy", ["Math", "Bit Manipulation", "Recursion"], 45.1),
        ("Implement Queue using Stacks", "Easy", ["Stack", "Design", "Queue"], 62.5),
        ("Number of Digit One", "Hard", ["Math", "Recursion", "Dynamic Programming"], 33.5),
        ("Palindrome Linked List", "Easy", ["Linked List", "Two Pointers", "Stack", "Recursion"], 49.5),
        ("Lowest Common Ancestor of a Binary Search Tree", "Medium", ["Tree", "DFS", "Binary Search Tree"], 60.5),
        ("Lowest Common Ancestor of a Binary Tree", "Medium", ["Tree", "DFS"], 58.5),
        ("Delete Node in a Linked List", "Medium", ["Linked List"], 75.5),
        ("Product of Array Except Self", "Medium", ["Array", "Prefix Sum"], 64.5),
        ("Sliding Window Maximum", "Hard", ["Array", "Queue", "Sliding Window", "Heap", "Monotonic Queue"], 46.5),
        ("Search a 2D Matrix II", "Medium", ["Array", "Binary Search", "Divide and Conquer", "Matrix"], 49.5),
        ("Different Ways to Add Parentheses", "Medium", ["Math", "String", "Dynamic Programming", "Recursion", "Memoization"], 71.5),
        ("Valid Anagram", "Easy", ["Hash Table", "String", "Sorting"], 63.5),
        ("Binary Tree Paths", "Easy", ["String", "Backtracking", "Tree", "DFS"], 58.9),
        ("Anagram", "Easy", ["Hash Table", "String"], 63.0),
        ("Shortest Word Distance", "Easy", ["Array", "String"], 58.5),
        ("Strobogrammatic Number", "Easy", ["Array", "String", "Recursion"], 46.5),
    ]

    problems = []
    for i, (title, diff, tops, rate) in enumerate(real_problems):
        problems.append({
            "id": str(i + 1),
            "title": title,
            "difficulty": diff,
            "description": f"## {title}\n\nSolve this classic {diff} level problem.\n\n### Approach\nThink carefully about the constraints and choose the right data structure.\n\n### Key Insight\nConsider the time and space complexity tradeoffs.",
            "examples": [{"input": "See problem statement", "output": "See expected output", "explanation": "Work through the examples carefully"}],
            "constraints": ["1 <= n <= 10^4", "Time: O(n) or better", "Space: O(n) or better"],
            "topicTags": [{"name": t} for t in tops],
            "acRate": rate,
            "hints": [f"Think about using {tops[0]} approach", "Consider edge cases like empty input"],
        })

    # Fill up to 500 with generated problems
    extra_topics = [
        ["Array", "Hash Table"], ["String", "Dynamic Programming"], ["Tree", "BFS"],
        ["Graph", "DFS"], ["Array", "Two Pointers"], ["Binary Search"],
        ["Stack", "Queue"], ["Greedy"], ["Backtracking"], ["Sliding Window", "Array"],
        ["Linked List"], ["Heap", "Priority Queue"], ["Trie"], ["Union Find"],
        ["Bit Manipulation"], ["Math"], ["Matrix"], ["Monotonic Stack"],
    ]
    diffs = ["Easy", "Medium", "Hard"]
    for i in range(len(real_problems), 500):
        d = diffs[i % 3]
        t = extra_topics[i % len(extra_topics)]
        problems.append({
            "id": str(i + 1),
            "title": f"DSA Challenge {i+1}: {t[0]} Problem",
            "difficulty": d,
            "description": f"## DSA Challenge {i+1}\n\nA {d} level problem involving {', '.join(t)}.\n\nGiven the input, find the optimal solution.",
            "examples": [{"input": "nums = [1,2,3,4,5]", "output": "15", "explanation": "Sum of all elements"}],
            "constraints": ["1 <= n <= 10^4", "-10^4 <= nums[i] <= 10^4"],
            "topicTags": [{"name": topic} for topic in t],
            "acRate": round(30 + (i % 40), 1),
            "hints": [f"Consider using {t[0]}", "Think about edge cases"],
        })

    return problems


def seed():
    print("🌱 CodeArena AI — Database Seeder")
    print("=" * 50)

    with engine.connect() as conn:
        conn.execute(text(CREATE_TABLE))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_problems_difficulty ON problems(difficulty)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_problems_topics ON problems USING GIN(topics)"))
        conn.commit()
    print("✅ Tables created")

    raw_problems = fetch_problems()

    session = Session()
    inserted = errors = 0
    seen_slugs = set()
    seen_ids = set()

    for i, raw in enumerate(tqdm(raw_problems, desc="Seeding")):
        try:
            title = raw.get("title", raw.get("name", f"Problem {i+1}"))
            slug = raw.get("titleSlug", raw.get("slug", slugify(title)))
            difficulty = raw.get("difficulty", "Medium").capitalize()
            if difficulty not in ("Easy", "Medium", "Hard"):
                difficulty = "Medium"

            topics = []
            for tag in raw.get("topicTags", raw.get("topics", [])):
                if isinstance(tag, dict):
                    topics.append(tag.get("name", ""))
                elif isinstance(tag, str):
                    topics.append(tag)
            topics = [t for t in topics if t]

            leetcode_id = str(raw.get("id", raw.get("questionId", i + 1)))

            # Deduplicate
            if leetcode_id in seen_ids:
                leetcode_id = f"{leetcode_id}-{i}"
            seen_ids.add(leetcode_id)

            original_slug = slug or slugify(title)
            slug = original_slug
            counter = 1
            while slug in seen_slugs:
                slug = f"{original_slug}-{counter}"
                counter += 1
            seen_slugs.add(slug)

            examples_json = json.dumps(raw.get("examples", []))
            constraints_json = json.dumps(raw.get("constraints", []))
            snippets_json = json.dumps(raw.get("codeSnippets", {}))
            hints_list = raw.get("hints", [])
            acceptance = float(raw.get("acRate", raw.get("acceptance_rate", 0)) or 0)

            session.execute(text("""
                INSERT INTO problems
                    (leetcode_id, title, slug, difficulty, description,
                     examples, constraints, topics, acceptance_rate,
                     code_snippets, hints)
                VALUES
                    (%(leetcode_id)s, %(title)s, %(slug)s, %(difficulty)s, %(description)s,
                     %(examples)s::jsonb, %(constraints)s::jsonb, %(topics)s,
                     %(acceptance_rate)s, %(code_snippets)s::jsonb, %(hints)s)
                ON CONFLICT (leetcode_id) DO NOTHING
            """), {
                "leetcode_id": leetcode_id,
                "title": title,
                "slug": slug,
                "difficulty": difficulty,
                "description": raw.get("description", raw.get("content", f"Solve this {difficulty} problem.")),
                "examples": examples_json,
                "constraints": constraints_json,
                "topics": topics,
                "acceptance_rate": acceptance,
                "code_snippets": snippets_json,
                "hints": hints_list,
            })
            inserted += 1

            if inserted % 50 == 0:
                session.commit()

        except Exception as e:
            errors += 1
            session.rollback()
            if errors <= 3:
                print(f"\n⚠️  Error on problem {i}: {e}")

    session.commit()
    session.close()

    print(f"\n{'='*50}")
    print(f"✅ Seeding complete! Inserted: {inserted} | Errors: {errors}")

    with engine.connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM problems")).scalar()
        counts = conn.execute(text("SELECT difficulty, COUNT(*) FROM problems GROUP BY difficulty ORDER BY difficulty")).fetchall()
    print(f"\n📊 Database Stats:")
    print(f"   Total   : {total}")
    for row in counts:
        print(f"   {row[0]:<8}: {row[1]}")


if __name__ == "__main__":
    seed()
