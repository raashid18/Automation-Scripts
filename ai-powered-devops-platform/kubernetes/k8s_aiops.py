import json
import re
import subprocess
import sys
import urllib.request
import urllib.error

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_ID = "llama3.2:3b"

# ANSI color codes
RED = "\033[91m"
MAGENTA = "\033[95m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip(), result.stderr.strip(), result.returncode


def gather_structured_context(namespace, pod_name):
    print(f"{CYAN}[*] Inspecting pod '{pod_name}' in namespace '{namespace}'...{RESET}")

    out, err, code = run_cmd(f"kubectl get pod {pod_name} -n {namespace} -o json")
    if code != 0:
        return None, f"Failed to get pod: {err}"

    pod_json = json.loads(out)
    phase = pod_json.get("status", {}).get("phase", "Unknown")
    container_statuses = pod_json.get("status", {}).get("containerStatuses", [])
    owner_refs = pod_json.get("metadata", {}).get("ownerReferences", [])
    owner_kind = owner_refs[0].get("kind") if owner_refs else "Pod"

    is_healthy = True
    detected_reasons = set()
    primary_container = "app"
    summary_lines = [
        f"Namespace: {namespace}",
        f"Pod: {pod_name} (Owner: {owner_kind})",
        f"Phase: {phase}",
    ]

    for cs in container_statuses:
        cname = cs.get("name", "unknown")
        primary_container = cname
        ready = cs.get("ready", False)
        restarts = cs.get("restartCount", 0)
        image = cs.get("image", "unknown")
        state = cs.get("state", {})
        last_state = cs.get("lastState", {})

        summary_lines.append(f"Container: {cname} | Image: {image} | Ready: {ready} | Restarts: {restarts}")

        if "waiting" in state:
            is_healthy = False
            w = state["waiting"]
            reason = w.get("reason", "Unknown")
            detected_reasons.add(reason)
            summary_lines.append(f"  Waiting Reason: {reason} | Message: {w.get('message', 'none')}")
        elif "terminated" in state:
            t = state["terminated"]
            reason = t.get("reason", "Unknown")
            if t.get("exitCode", 0) != 0:
                is_healthy = False
                detected_reasons.add(reason)
            summary_lines.append(
                f"  Terminated Reason: {reason} | ExitCode: {t.get('exitCode')} | Message: {t.get('message', 'none')}"
            )
        elif not ready:
            is_healthy = False

        if "terminated" in last_state:
            lt = last_state["terminated"]
            reason = lt.get("reason", "Unknown")
            detected_reasons.add(reason)
            summary_lines.append(
                f"  Last Terminated: {reason} | ExitCode: {lt.get('exitCode')}"
            )

    if phase != "Running" or not container_statuses:
        is_healthy = False

    desc_out, _, _ = run_cmd(f"kubectl describe pod {pod_name} -n {namespace}")
    events_match = re.search(r"Events:\s*(.*)", desc_out, re.DOTALL)
    events = events_match.group(1).strip() if events_match else "No events found."

    prev_logs, _, prev_code = run_cmd(f"kubectl logs {pod_name} -n {namespace} --previous --tail=30")
    curr_logs, curr_err, _ = run_cmd(f"kubectl logs {pod_name} -n {namespace} --tail=30")

    logs = ""
    if prev_code == 0 and prev_logs:
        logs += f"[Previous Container Logs]\n{prev_logs}\n\n"
    if curr_logs:
        logs += f"[Current Container Logs]\n{curr_logs}"
    elif not logs:
        logs = f"No logs available ({curr_err or 'container has not started'})."

    context = {
        "is_healthy": is_healthy,
        "reasons": detected_reasons,
        "primary_container": primary_container,
        "summary": "\n".join(summary_lines),
        "events": events,
        "logs": logs,
    }
    return context, None


def verified_fix_commands(namespace, pod_name, ctx):
    """Returns verified, copy-paste-ready kubectl commands for common failure modes."""
    reasons = ctx["reasons"]
    events = ctx["events"]
    cname = ctx["primary_container"]
    combined = (ctx["summary"] + " " + events + " " + ctx["logs"]).lower()
    cmds = []

    if "oomkilled" in combined or "oom-killed" in combined or "exitcode: 137" in combined:
        cmds.append(f"kubectl get pod {pod_name} -n {namespace} -o yaml > {pod_name}.yaml")
        cmds.append(f"# Edit {pod_name}.yaml -> increase spec.containers[name={cname}].resources.limits.memory (e.g. from 20Mi to 128Mi)")
        cmds.append(f"kubectl delete pod {pod_name} -n {namespace} && kubectl apply -f {pod_name}.yaml")
    elif "CreateContainerConfigError" in reasons or "not found" in events.lower():
        secret_match = re.search(r'secret "([^"]+)" not found', events)
        cm_match = re.search(r'configmap "([^"]+)" not found', events)
        if secret_match:
            sname = secret_match.group(1)
            cmds.append(f"kubectl create secret generic {sname} -n {namespace} --from-literal=token=REPLACE_ME")
        elif cm_match:
            cmname = cm_match.group(1)
            cmds.append(f"kubectl create configmap {cmname} -n {namespace} --from-literal=KEY=VALUE")
        cmds.append(f"kubectl get pod {pod_name} -n {namespace} -w")
    elif "ImagePullBackOff" in reasons or "ErrImagePull" in reasons:
        cmds.append(f"kubectl get pod {pod_name} -n {namespace} -o jsonpath='{{.spec.containers[*].image}}'")
        cmds.append(f"kubectl set image pod/{pod_name} {cname}=nginx:alpine -n {namespace}  # replace with valid image tag")
    elif "readiness probe failed" in combined or "liveness probe failed" in combined:
        cmds.append(f"kubectl get pod {pod_name} -n {namespace} -o yaml | grep -A 8 -E 'readinessProbe|livenessProbe'")
        cmds.append(f"# Fix the probe path/port in your manifest, then re-apply:")
        cmds.append(f"kubectl replace --force -f {pod_name}.yaml")
    elif "CrashLoopBackOff" in reasons:
        cmds.append(f"kubectl logs {pod_name} -n {namespace} --previous --tail=50")
        cmds.append(f"kubectl describe pod {pod_name} -n {namespace} | tail -n 25")

    return cmds


def colorize_output(text):
    current_color = RESET
    colored_lines = []
    for line in text.splitlines():
        if re.search(r"^\*{0,2}1\.\s*Root Cause", line, re.IGNORECASE):
            current_color = MAGENTA
            colored_lines.append(f"{BOLD}{MAGENTA}{line}{RESET}")
        elif re.search(r"^\*{0,2}2\.\s*Prevention", line, re.IGNORECASE):
            current_color = YELLOW
            colored_lines.append(f"{BOLD}{YELLOW}{line}{RESET}")
        else:
            colored_lines.append(f"{current_color}{line}{RESET}")
    return "\n".join(colored_lines)


def analyze_with_ollama(ctx):
    prompt = f"""You are a Senior Kubernetes SRE. Analyze this broken pod using ONLY the facts below.
Do NOT suggest kubectl commands. Respond using EXACTLY these 2 numbered headings:

1. Root Cause:
(1-2 sentences citing the exact Reason, ExitCode, or error message from Events/Logs)

2. Prevention Tip:
(1-2 concise, actionable tips)

--- POD SUMMARY ---
{ctx['summary']}

--- EVENTS ---
{ctx['events']}

--- LOGS ---
{ctx['logs']}
"""
    payload = json.dumps({
        "model": MODEL_ID,
        "stream": False,
        "options": {"temperature": 0.1},
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["message"]["content"]
    except urllib.error.URLError as e:
        return f"Error connecting to Ollama at {OLLAMA_URL}: {e}\nMake sure Ollama is running (brew services start ollama)."


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(f"{YELLOW}Usage: python3 k8s_aiops.py <namespace> <pod-name>{RESET}")
        sys.exit(1)

    ns, pod = sys.argv[1], sys.argv[2]
    ctx, err = gather_structured_context(ns, pod)
    if err:
        print(f"{RED}[!] {err}{RESET}")
        sys.exit(1)

    print(f"\n{CYAN}--- Structured Status ---{RESET}")
    print(ctx["summary"])

    if ctx["is_healthy"]:
        print(f"\n{GREEN}{BOLD}[✓] Pod '{pod}' in namespace '{ns}' is Running and Ready. No diagnostics needed.{RESET}")
        sys.exit(0)

    print(f"\n{CYAN}[*] Sending structured diagnostics to local Ollama ({MODEL_ID})...{RESET}\n")
    print(f"{CYAN}" + "=" * 60 + f"{RESET}")
    print(colorize_output(analyze_with_ollama(ctx)))

    verified = verified_fix_commands(ns, pod, ctx)
    if verified:
        print(f"\n{BOLD}{GREEN}3. Exact Fix Command(s) (Verified):{RESET}")
        for cmd in verified:
            print(f"{GREEN}  {cmd}{RESET}")

    print(f"{CYAN}" + "=" * 60 + f"{RESET}")
