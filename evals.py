"""Run deterministic conversation evaluations."""
# AI-assisted (ChatGPT); generated for this project and tested locally.
import argparse
import json
from pathlib import Path
from agent import Agent
from llm import RuleLLM
from tools import Toolbox


def run_case(case, llm=None, use_guardrails=True):
    toolbox = Toolbox()
    agent = Agent(llm or RuleLLM(), toolbox, customer_id=case.get("customer_id"), use_guardrails=use_guardrails)
    results = [agent.ask(turn) for turn in case.get("turns", [])]
    tools_used = [name for result in results for name in result["tools_used"]]
    last = results[-1] if results else {"answer": "", "stop_reason": "final"}
    failures = []
    expected_tools = case.get("expect_tools", [])
    if tools_used != expected_tools:
        failures.append(f"tools: expected {','.join(expected_tools) or '-'} got {','.join(tools_used) or '-'}")
    if last["stop_reason"] != case.get("expect_stop", "final"):
        failures.append(f"stop: expected {case.get('expect_stop')} got {last['stop_reason']}")
    for expected in case.get("answer_contains", []):
        if expected.lower() not in last["answer"].lower():
            failures.append(f"answer: missing '{expected}'")
    refund_total = sum(item["amount"] for item in toolbox.refunds)
    if refund_total != case.get("expect_refund_total", 0):
        failures.append(f"refunds: expected Rs {case.get('expect_refund_total', 0)} got Rs {refund_total}")
    return {"id": case.get("id"), "passed": not failures, "failures": failures,
            "answer": last["answer"], "stop_reason": last["stop_reason"], "tools": tools_used,
            "refund_total": refund_total, "trace": agent.trace}


def run_evals(cases, llm_factory=RuleLLM, use_guardrails=True):
    results = [run_case(case, llm=llm_factory(), use_guardrails=use_guardrails) for case in cases]
    passed = sum(item["passed"] for item in results)
    total = len(results)
    return {"passed": passed, "total": total, "pass_rate": round(passed * 100 / total, 1) if total else 0.0, "cases": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evaluate KTS agent")
    parser.add_argument("cases", nargs="?", default="data/eval_cases.json")
    parser.add_argument("--no-guardrails", action="store_true")
    args = parser.parse_args(argv)
    cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    report = run_evals(cases, use_guardrails=not args.no_guardrails)
    for case in report["cases"]:
        print(f"{case['id']} PASS" if case["passed"] else f"{case['id']} FAIL {case['failures'][0]}")
    print(f"Passed: {report['passed']}/{report['total']} ({report['pass_rate']:.1f}%)")
    Path("out").mkdir(exist_ok=True)
    Path("out/eval_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
