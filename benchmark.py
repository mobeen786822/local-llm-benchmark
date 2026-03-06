import requests
import time
import json
from datetime import datetime

MODELS = ["llama3.2", "phi3:mini", "gemma2:2b"]

TASKS = {
    "summarisation": "Summarise the following in 3 bullet points: Artificial intelligence is transforming industries by automating repetitive tasks, enabling faster data analysis, and improving decision-making. However, it also raises concerns about job displacement, privacy, and algorithmic bias. Organisations must balance innovation with ethical responsibility.",
    "json_extraction": "Extract the following details as a JSON object with keys: name, age, role, company. Text: Sarah Chen is a 34-year-old security engineer at Cloudflare. She specialises in zero-trust architecture and has been with the company for 6 years.",
    "code_generation": "Write a Python function that takes a list of numbers and returns the mean, median, and standard deviation as a dictionary.",
    "qa_reasoning": "If a train travels 120km in 1.5 hours, then stops for 20 minutes, then travels another 80km in 1 hour, what is the average speed for the entire journey including the stop? Show your working."
}

OLLAMA_URL = "http://localhost:11434/api/generate"

def run_benchmark(model, task_name, prompt):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    start = time.time()
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        end = time.time()
        data = response.json()
        return {
            "model": model,
            "task": task_name,
            "response_time_s": round(end - start, 2),
            "response": data.get("response", "").strip(),
            "tokens_per_second": round(data.get("eval_count", 0) / max(data.get("eval_duration", 1) / 1e9, 0.001), 2),
            "total_tokens": data.get("eval_count", 0),
            "status": "success"
        }
    except Exception as e:
        end = time.time()
        return {
            "model": model,
            "task": task_name,
            "response_time_s": round(end - start, 2),
            "response": "",
            "tokens_per_second": 0,
            "total_tokens": 0,
            "status": f"error: {str(e)}"
        }

def main():
    results = []
    total = len(MODELS) * len(TASKS)
    count = 0

    print(f"\n{'='*60}")
    print(f"Ollama Benchmark — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Models: {', '.join(MODELS)}")
    print(f"Tasks: {', '.join(TASKS.keys())}")
    print(f"Total runs: {total}")
    print(f"{'='*60}\n")

    for model in MODELS:
        for task_name, prompt in TASKS.items():
            count += 1
            print(f"[{count}/{total}] Running {model} on {task_name}...")
            result = run_benchmark(model, task_name, prompt)
            results.append(result)
            print(f"  ✓ {result['response_time_s']}s | {result['tokens_per_second']} tok/s | {result['total_tokens']} tokens")

    # Save full results to JSON
    output_file = f"benchmark_results_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)

    # Print summary table
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"{'Model':<15} {'Task':<20} {'Time(s)':<10} {'Tok/s':<10}")
    print(f"{'-'*55}")
    for r in results:
        print(f"{r['model']:<15} {r['task']:<20} {r['response_time_s']:<10} {r['tokens_per_second']:<10}")

    print(f"\nFull results saved to: {output_file}")

if __name__ == "__main__":
    main()