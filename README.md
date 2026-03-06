# Local LLM Benchmark — Ollama on CPU

A structured benchmark comparing three small language models (Llama 3.2, Phi-3 Mini, Gemma 2) running entirely offline via Ollama on a CPU-only Ubuntu VM. No GPU, no cloud API, no cost per token.

**Hardware:** VirtualBox Ubuntu VM · AMD CPU · 7.6GB RAM · CPU-only inference  
**Date:** March 2026

---

## Why This Matters

Running LLMs locally is a real constraint in enterprise environments — privacy requirements, air-gapped systems, latency-sensitive applications, and cost control all push teams toward local inference. This benchmark documents what that looks like in practice: which models are reliable, where they fail, and what the speed vs quality tradeoffs actually are on consumer hardware.

---

## Models Tested

| Model | Size on Disk | Parameters | Provider |
|---|---|---|---|
| llama3.2 | 2.0 GB | 3B | Meta |
| phi3:mini | 2.2 GB | 3.8B | Microsoft |
| gemma2:2b | 1.6 GB | 2B | Google |

---

## Tasks

Each model was evaluated on four tasks designed to test different capability dimensions:

- **Summarisation** — Condense a paragraph into 3 bullet points
- **JSON Extraction** — Extract structured data from unstructured text
- **Code Generation** — Write a Python function with specific requirements
- **QA / Reasoning** — Multi-step arithmetic word problem with working shown

---

## Results

### Performance Summary

| Model | Task | Time (s) | Tok/s | Tokens | Status |
|---|---|---|---|---|---|
| llama3.2 | summarisation | 46.11 | 2.80 | 73 | ✅ |
| llama3.2 | json_extraction | 33.62 | 2.67 | 44 | ✅ |
| llama3.2 | code_generation | 41.77 | 2.62 | 87 | ✅ |
| llama3.2 | qa_reasoning | 95.08 | 2.46 | 196 | ✅ |
| phi3:mini | summarisation | 40.25 | 3.50 | 67 | ✅ |
| phi3:mini | json_extraction | 120.26 | 0 | 0 | ❌ Timeout |
| phi3:mini | code_generation | 46.62 | 3.85 | 146 | ✅ |
| phi3:mini | qa_reasoning | 57.95 | 3.69 | 170 | ✅ |
| gemma2:2b | summarisation | 28.47 | 4.80 | 81 | ✅ |
| gemma2:2b | json_extraction | 18.66 | 4.02 | 47 | ✅ |
| gemma2:2b | code_generation | 120.15 | 0 | 0 | ❌ Timeout |
| gemma2:2b | qa_reasoning | 67.56 | 3.64 | 219 | ✅ |

---

### Quality Assessment

**Summarisation** — All three models passed with comparable quality. Gemma 2 produced the best formatted output (bold section headers) and was the fastest at 28s.

**JSON Extraction** — Llama 3.2 and Gemma 2 both produced correct, well-formed JSON. Phi-3 Mini timed out completely at 120s with zero tokens — likely stuck in a generation loop. This is a significant reliability finding for structured output tasks.

**Code Generation** — Phi-3 Mini produced the best response: used Python's stdlib `statistics` module (no external dependencies), included example usage, and was clean and idiomatic. Llama 3.2 was correct but unnecessarily imported NumPy. Gemma 2 timed out completely.

**QA / Reasoning** — Llama 3.2 produced the most accurate answer (70.7 km/h, correct). Gemma 2 had the clearest step-by-step layout but made an arithmetic error, giving 80 km/h. Phi-3 Mini gave a wrong answer (109.67 km/h) and produced a garbled sentence at the end.

---

## Key Findings

**Speed vs Reliability tradeoff is real.**
Gemma 2 is the fastest model at 4.8 tok/s and handles most tasks well, but timed out completely on code generation. You cannot rely on it for coding tasks without a fallback.

**Phi-3 Mini punches above its weight on code — but not structured output.**
Despite being the largest model tested, Phi-3 Mini produced the best code (stdlib-only, with examples) but completely failed on JSON extraction. Task-specific reliability matters more than parameter count.

**Llama 3.2 is the most reliable baseline.**
It completed all 4 tasks successfully, produced correct reasoning, and had no timeouts. It's the slowest (2.46–2.80 tok/s) but the only model with a 4/4 success rate.

**CPU-only inference is usable but slow.**
Response times range from 18s (Gemma 2, simple JSON) to 95s (Llama 3.2, multi-step reasoning). For interactive applications this is too slow. For batch processing, background jobs, or privacy-constrained environments it's viable.

**Timeouts reveal task-model incompatibilities that benchmarks alone miss.**
Two of the 12 runs timed out at 120s. This wouldn't surface in a simple quality rating — you need to actually run the models under real conditions to find these failure modes.

---

## Recommendations

| Use Case | Recommended Model | Reason |
|---|---|---|
| General purpose / reliability | llama3.2 | Only model with 4/4 task completion |
| Speed-sensitive, non-code tasks | gemma2:2b | Fastest tok/s, good quality on most tasks |
| Code generation | phi3:mini | Best code quality, stdlib-only responses |
| Structured JSON output | gemma2:2b or llama3.2 | Phi-3 Mini timed out on this task |
| Multi-step reasoning | llama3.2 | Most accurate on arithmetic reasoning |

---

## How to Run

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull models
ollama pull llama3.2
ollama pull phi3:mini
ollama pull gemma2:2b

# Set up environment
python3 -m venv ~/ollama-bench
source ~/ollama-bench/bin/activate
pip install requests

# Run benchmark
python benchmark.py
```

Results are saved to `benchmark_results_YYYYMMDD_HHMM.json`.

---

## Files

- `benchmark.py` — Benchmark script
- `benchmark_results_20260306_1139.json` — Raw results from this run
