from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import subprocess, tempfile, os, time, resource
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/submissions", tags=["Submissions"])

LANGUAGE_CONFIG = {
    "python": {"ext": "py",  "cmd": ["python3", "{file}"], "timeout": 10},
    "javascript": {"ext": "js", "cmd": ["node", "{file}"], "timeout": 10},
    "cpp": {
        "ext": "cpp",
        "compile": ["g++", "-O2", "-o", "{out}", "{file}"],
        "cmd": ["{out}"],
        "timeout": 15,
    },
    "java": {
        "ext": "java",
        "compile": ["javac", "{file}"],
        "cmd": ["java", "-cp", "{dir}", "Solution"],
        "timeout": 15,
    },
}


class RunRequest(BaseModel):
    code: str
    language: str = "python"
    stdin: Optional[str] = ""
    problem_slug: Optional[str] = None


class SubmitRequest(BaseModel):
    code: str
    language: str = "python"
    problem_slug: str
    test_cases: Optional[list] = []


@router.post("/run")
async def run_code(req: RunRequest):
    """Execute code safely and return output."""
    if req.language not in LANGUAGE_CONFIG:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {req.language}")

    config = LANGUAGE_CONFIG[req.language]
    start_time = time.time()

    with tempfile.TemporaryDirectory() as tmpdir:
        fname = "Solution" if req.language == "java" else "solution"
        filepath = os.path.join(tmpdir, f"{fname}.{config['ext']}")

        with open(filepath, "w") as f:
            f.write(req.code)

        # Compile if needed
        if "compile" in config:
            out_path = os.path.join(tmpdir, "solution_bin")
            compile_cmd = [
                c.replace("{file}", filepath)
                 .replace("{out}", out_path)
                 .replace("{dir}", tmpdir)
                for c in config["compile"]
            ]
            try:
                result = subprocess.run(
                    compile_cmd, capture_output=True, text=True, timeout=30
                )
                if result.returncode != 0:
                    return {"status": "compile_error", "error": result.stderr, "output": ""}
            except subprocess.TimeoutExpired:
                return {"status": "timeout", "error": "Compilation timed out", "output": ""}

        # Run
        run_cmd = [
            c.replace("{file}", filepath)
             .replace("{out}", os.path.join(tmpdir, "solution_bin"))
             .replace("{dir}", tmpdir)
            for c in config["cmd"]
        ]

        try:
            result = subprocess.run(
                run_cmd,
                input=req.stdin or "",
                capture_output=True,
                text=True,
                timeout=config["timeout"],
                cwd=tmpdir,
            )
            elapsed = time.time() - start_time
            return {
                "status": "success" if result.returncode == 0 else "runtime_error",
                "output": result.stdout[:5000],
                "error": result.stderr[:2000] if result.stderr else "",
                "runtime_ms": round(elapsed * 1000, 2),
            }
        except subprocess.TimeoutExpired:
            return {"status": "time_limit_exceeded", "output": "", "error": "Time limit exceeded", "runtime_ms": config["timeout"] * 1000}
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return {"status": "error", "output": "", "error": str(e), "runtime_ms": 0}


@router.post("/submit")
async def submit_solution(req: SubmitRequest):
    """Run against all test cases and return verdict."""
    if not req.test_cases:
        return {"verdict": "No test cases provided", "passed": 0, "total": 0}

    results = []
    for i, tc in enumerate(req.test_cases):
        run_req = RunRequest(
            code=req.code,
            language=req.language,
            stdin=tc.get("input", ""),
        )
        result = await run_code(run_req)
        expected = str(tc.get("expected_output", "")).strip()
        actual = result.get("output", "").strip()
        passed = actual == expected

        results.append({
            "test_case": i + 1,
            "passed": passed,
            "expected": expected,
            "actual": actual,
            "runtime_ms": result.get("runtime_ms", 0),
            "status": result.get("status", "unknown"),
        })

    total_passed = sum(1 for r in results if r["passed"])
    all_passed = total_passed == len(results)

    return {
        "verdict": "Accepted" if all_passed else "Wrong Answer",
        "passed": total_passed,
        "total": len(results),
        "results": results,
        "score": round(total_passed / len(results) * 100, 1) if results else 0,
    }
