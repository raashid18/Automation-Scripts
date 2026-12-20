import json
import subprocess
from datetime import datetime
from pathlib import Path

LOG_FILE = Path.home() / "automations" / "pod_health.log"
KUBECTL_PATH = "/usr/local/bin/kubectl"  # Run 'which kubectl' to confirm your path

def get_pods():
    result = subprocess.run(
        [KUBECTL_PATH, "get", "pods", "--all-namespaces", "-o", "json"],
        capture_output=True,
        text=True,
        check=True
    )
    return json.loads(result.stdout).get("items", [])

def check_pod_health():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    unhealthy_pods = []

    try:
        pods = get_pods()
    except subprocess.CalledProcessError as e:
        with open(LOG_FILE, "a") as f:
            f.write(f"[{timestamp}] [ERROR] Failed to run kubectl: {e.stderr.strip()}\n")
        return

    for pod in pods:
        name = pod["metadata"]["name"]
        namespace = pod["metadata"]["namespace"]
        phase = pod["status"].get("phase", "Unknown")

        # Check for container-level waiting/terminated errors (e.g., CrashLoopBackOff)
        reason = phase
        for container in pod["status"].get("containerStatuses", []):
            state = container.get("state", {})
            if "waiting" in state:
                reason = state["waiting"].get("reason", phase)
            elif "terminated" in state and state["terminated"].get("exitCode", 0) != 0:
                reason = state["terminated"].get("reason", "Error")

        if phase not in ("Running", "Succeeded") or reason != phase:
            unhealthy_pods.append(f"{namespace}/{name} ({reason})")

    with open(LOG_FILE, "a") as f:
        if unhealthy_pods:
            f.write(f"[{timestamp}] [WARNING] Unhealthy pods found ({len(unhealthy_pods)}): {', '.join(unhealthy_pods)}\n")
        else:
            f.write(f"[{timestamp}] [OK] All {len(pods)} pods are healthy.\n")

if __name__ == "__main__":
    check_pod_health()

