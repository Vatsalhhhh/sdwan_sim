#!/usr/bin/env python3
import argparse
import random
import matplotlib.pyplot as plt
import pandas as pd
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

# -----------------------------
# Data Models
# -----------------------------
@dataclass
class Link:
    name: str
    weight: int
    base_latency: float
    base_jitter: float
    base_loss: float
    bandwidth: float
    is_up: bool = True

    # dynamic metrics (updated each tick)
    latency: float = 0.0
    jitter: float = 0.0
    loss: float = 0.0

    def update_metrics(self, scenario: str, t: int, rng: random.Random) -> None:

        if not self.is_up:
            self.latency, self.jitter, self.loss = 9999, 9999, 100.0
            return

        # Start near base values with small random noise
        self.latency = max(1.0, self.base_latency + rng.uniform(-2.0, 2.0))
        self.jitter  = max(0.1, self.base_jitter + rng.uniform(-1.0, 1.0))
        self.loss    = max(0.0, self.base_loss + rng.uniform(-0.2, 0.2))

        # Scenario injection: broadband jitter storm
        if scenario == "broadband_jitter" and self.name == "Broadband":
            # create periodic jitter spikes
            if t % 10 in (6, 7, 8):
                self.jitter += rng.uniform(15, 30)   # big jitter spike
                self.loss   += rng.uniform(0.5, 1.0)

        # Optional scenario: occasional LTE drop (kept mild)
        if scenario == "broadband_jitter" and self.name == "LTE":
            if t % 37 == 0 and t != 0:
                self.loss += rng.uniform(1.0, 2.0)


@dataclass
class AppSLA:
    name: str
    max_latency: float
    max_jitter: float
    max_loss: float


# -----------------------------
# Policy Engine
# -----------------------------
def meets_sla(link: Link, sla: AppSLA) -> bool:
    return link.is_up and link.latency <= sla.max_latency and link.jitter <= sla.max_jitter and link.loss <= sla.max_loss

def score_link(link: Link, sla: AppSLA) -> float:
    """
    Lower score = better.
    Weights tuned for readability, not scientific accuracy.
    """
    return (1.0 * link.latency) + (2.0 * link.jitter) + (50.0 * link.loss) - (0.1 * link.bandwidth)

class WeightedRR:
    def __init__(self) -> None:
        self.counters: Dict[str, int] = {}

    def pick(self, key: str, candidates: List[Link]) -> Link:
        """Weighted round robin among candidates (stable order)."""
        if not candidates:
            raise ValueError("No candidates")
        # Expand by weights (small set, fine for demo)
        expanded: List[Link] = []
        for c in candidates:
            expanded.extend([c] * max(1, c.weight))
        idx = self.counters.get(key, 0) % len(expanded)
        self.counters[key] = idx + 1
        return expanded[idx]

# -----------------------------
# Simulation
# -----------------------------
def run_sim(scenario: str, ticks: int, seed: int) -> None:
    rng = random.Random(seed)

    # Define links (typical)
    links = [
        Link("MPLS",     weight=2, base_latency=20, base_jitter=2,  base_loss=0.1, bandwidth=50),
        Link("Broadband",weight=3, base_latency=35, base_jitter=5,  base_loss=0.3, bandwidth=200),
        Link("LTE",      weight=1, base_latency=60, base_jitter=10, base_loss=1.0, bandwidth=30),
    ]

    # Define app SLAs
    apps = [
        AppSLA("Voice",         max_latency=80,  max_jitter=10, max_loss=1.0),
        AppSLA("Business",      max_latency=150, max_jitter=30, max_loss=2.0),
        AppSLA("BulkTransfer",  max_latency=400, max_jitter=80, max_loss=5.0),
    ]

    rr = WeightedRR()

    # Track current selected link per app
    current: Dict[str, str] = {a.name: "" for a in apps}

    # Stats
    switches: Dict[str, int] = {a.name: 0 for a in apps}
    sla_ok: Dict[str, int] = {a.name: 0 for a in apps}
    total: Dict[str, int] = {a.name: 0 for a in apps}
    avg_latency: Dict[str, float] = {a.name: 0.0 for a in apps}
    avg_jitter: Dict[str, float] = {a.name: 0.0 for a in apps}
    avg_loss: Dict[str, float] = {a.name: 0.0 for a in apps}

    print(f"\n=== SD-WAN Simulation | scenario={scenario} ticks={ticks} seed={seed} ===\n")

    for t in range(ticks):
        # Update link metrics
        for ln in links:
            ln.update_metrics(scenario, t, rng)

        for app in apps:
            total[app.name] += 1

            # Candidate links that meet SLA
            good = [ln for ln in links if meets_sla(ln, app)]

            chosen: Optional[Link] = None

            if good:
                # If multiple meet SLA, choose by weighted RR among the best-scoring subset
                # 1) score all good links
                scored = sorted([(score_link(ln, app), ln) for ln in good], key=lambda x: x[0])
                best_score = scored[0][0]
                # 2) allow ties within small margin for RR
                margin = 5.0
                top = [ln for s, ln in scored if s <= best_score + margin]
                chosen = rr.pick(app.name, top)
            else:
                # If none meet SLA, choose "least bad" using score across all up links
                up_links = [ln for ln in links if ln.is_up]
                chosen = min(up_links, key=lambda ln: score_link(ln, app))

            # Log switching events
            prev = current[app.name]
            if prev and prev != chosen.name:
                switches[app.name] += 1
                # Make demo-friendly messages
                reason = "SLA change"
                print(f"[t={t:03d}] {app.name} switched {prev} → {chosen.name} ({reason})")
            current[app.name] = chosen.name

            # Update SLA success + averages for chosen
            if meets_sla(chosen, app):
                sla_ok[app.name] += 1

            avg_latency[app.name] += chosen.latency
            avg_jitter[app.name]  += chosen.jitter
            avg_loss[app.name]    += chosen.loss

    # Print summary table
    # -----------------------------
    # Summary + Graph Generation
    # -----------------------------
    print("\n--- Summary ---")
    header = f"{'App':<14} {'SLA%':>6} {'Switches':>9} {'AvgLat(ms)':>11} {'AvgJit(ms)':>11} {'AvgLoss(%)':>11} {'FinalLink':>10}"
    print(header)
    print("-" * len(header))

    app_names = []
    sla_values = []
    switch_values = []
    lat_values = []
    jit_values = []
    loss_values = []

    for app in apps:
        name = app.name
        sla_pct = (sla_ok[name] / total[name]) * 100.0
        al = avg_latency[name] / total[name]
        aj = avg_jitter[name] / total[name]
        lo = avg_loss[name] / total[name]

        print(f"{name:<14} {sla_pct:6.1f} {switches[name]:9d} {al:11.1f} {aj:11.1f} {lo:11.2f} {current[name]:>10}")

        app_names.append(name)
        sla_values.append(sla_pct)
        switch_values.append(switches[name])
        lat_values.append(al)
        jit_values.append(aj)
        loss_values.append(lo)

    # -----------------------------
    # Graph 1: SLA Success %
    # -----------------------------
    plt.figure()
    plt.bar(app_names, sla_values)
    plt.title("SLA Success Percentage")
    plt.ylabel("SLA %")
    plt.xlabel("Application")
    plt.ylim(0, 100)
    plt.savefig("sla_success.png")

    # -----------------------------
    # Graph 2: Path Switching
    # -----------------------------
    plt.figure()
    plt.bar(app_names, switch_values)
    plt.title("Number of Path Switches")
    plt.ylabel("Switch Count")
    plt.xlabel("Application")
    plt.savefig("path_switches.png")

    # -----------------------------
    # Graph 3: Average Latency
    # -----------------------------
    plt.figure()
    plt.bar(app_names, lat_values)
    plt.title("Average Latency (ms)")
    plt.ylabel("Latency (ms)")
    plt.xlabel("Application")
    plt.savefig("avg_latency.png")

    # -----------------------------
    # Graph 4: Average Jitter
    # -----------------------------
    plt.figure()
    plt.bar(app_names, jit_values)
    plt.title("Average Jitter (ms)")
    plt.ylabel("Jitter (ms)")
    plt.xlabel("Application")
    plt.savefig("avg_jitter.png")

    print("\nGraphs saved as:")
    print(" - sla_success.png")
    print(" - path_switches.png")
    print(" - avg_latency.png")
    print(" - avg_jitter.png")
    print("\nDemo done.\n")



def main() -> None:
    parser = argparse.ArgumentParser(description="SD-WAN path selection simulator (seminar demo).")
    parser.add_argument("--scenario", choices=["normal", "broadband_jitter"], default="normal")
    parser.add_argument("--ticks", type=int, default=60, help="Number of time steps (60 = ~1 min demo).")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    run_sim(args.scenario, args.ticks, args.seed)


if __name__ == "__main__":
    main()
