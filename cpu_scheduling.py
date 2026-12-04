"""CPU Scheduling Simulator.

Non-preemptive : First Come First Serve (FCFS), Shortest Job First (SJF)
Preemptive     : Shortest Remaining Time First (SRTF), Round Robin (RR)

Every algorithm returns a "timeline": a list of (label, start, end) blocks.
The Gantt chart and all the statistics are derived from that timeline.
"""

from collections import deque
from dataclasses import dataclass

IDLE = "IDLE"       # label used when the CPU has nothing to run
CHART_WIDTH = 80    # maximum width of one row of the Gantt chart


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int


def add_block(timeline, label, start, end):
    """Append a block, merging it with the previous one if the label repeats."""
    if timeline and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


# ---------------------------------------------------------------------------
# Scheduling algorithms
# ---------------------------------------------------------------------------

def run_non_preemptive(processes, priority):
    """Shared loop for non-preemptive algorithms.

    Whenever the CPU is free, the arrived process with the smallest
    priority(process) is selected and runs until it finishes.
    """
    pending = list(processes)
    timeline = []
    time = 0
    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:
            # Nothing has arrived yet: stay idle until the next arrival.
            next_arrival = min(p.arrival for p in pending)
            add_block(timeline, IDLE, time, next_arrival)
            time = next_arrival
            continue
        # min() keeps the first of equal items, so ties follow input order.
        current = min(ready, key=priority)
        add_block(timeline, current.pid, time, time + current.burst)
        time += current.burst
        pending.remove(current)
    return timeline


def fcfs(processes):
    """First Come First Serve: the earliest arrival runs first."""
    return run_non_preemptive(processes, lambda p: p.arrival)


def sjf(processes):
    """Non-preemptive SJF: the shortest burst runs first (tie: arrival)."""
    return run_non_preemptive(processes, lambda p: (p.burst, p.arrival))


def srtf(processes):
    """Preemptive SJF (Shortest Remaining Time First).

    The choice is re-evaluated at every arrival and every completion, since
    those are the only moments at which the shortest process can change.
    """
    remaining = {p.pid: p.burst for p in processes}
    timeline = []
    time = 0
    while remaining:
        ready = [p for p in processes if p.pid in remaining and p.arrival <= time]
        future = [p.arrival for p in processes if p.arrival > time]
        if not ready:
            add_block(timeline, IDLE, time, min(future))
            time = min(future)
            continue
        current = min(ready, key=lambda p: (remaining[p.pid], p.arrival))
        # Run until the process finishes or a new process arrives.
        end = time + remaining[current.pid]
        if future:
            end = min(end, min(future))
        add_block(timeline, current.pid, time, end)
        remaining[current.pid] -= end - time
        time = end
        if remaining[current.pid] == 0:
            del remaining[current.pid]
    return timeline


def round_robin(processes, quantum):
    """Round Robin: each process runs for at most `quantum` time units.

    A process that arrives while another is running joins the ready queue
    before the preempted process is put back at the end of it.
    """
    not_arrived = deque(sorted(processes, key=lambda p: p.arrival))
    ready = deque()
    remaining = {p.pid: p.burst for p in processes}
    timeline = []
    time = 0

    def admit():
        """Move every process that has arrived by now into the ready queue."""
        while not_arrived and not_arrived[0].arrival <= time:
            ready.append(not_arrived.popleft())

    while remaining:
        admit()
        if not ready:
            add_block(timeline, IDLE, time, not_arrived[0].arrival)
            time = not_arrived[0].arrival
            continue
        current = ready.popleft()
        run = min(quantum, remaining[current.pid])
        add_block(timeline, current.pid, time, time + run)
        time += run
        remaining[current.pid] -= run
        admit()  # new arrivals go ahead of the preempted process
        if remaining[current.pid] > 0:
            ready.append(current)
        else:
            del remaining[current.pid]
    return timeline


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def print_gantt_chart(timeline):
    """Draw the timeline as boxes, wrapping long charts onto several rows."""
    # Make every box wide enough for its label and for the time under it.
    widest = max(max(len(label), len(str(end))) for label, _, end in timeline)
    cell = widest + 2
    per_row = max(1, (CHART_WIDTH - 1) // (cell + 1))

    print("\nGantt Chart:")
    for i in range(0, len(timeline), per_row):
        row = timeline[i:i + per_row]
        border = "+" + "+".join("-" * cell for _ in row) + "+"
        names = "|" + "|".join(label.center(cell) for label, _, _ in row) + "|"
        times = str(row[0][1])
        for column, (_, _, end) in enumerate(row, start=1):
            # Pad so that each end time starts under the box's right edge.
            times = times.ljust(column * (cell + 1)) + str(end)
        print(border, names, border, times, sep="\n")


def print_results(title, processes, timeline):
    """Print the Gantt chart, the per-process table and the two averages."""
    # A process completes at the end of its last block in the timeline.
    completion = {label: end for label, _, end in timeline if label != IDLE}

    print("\n" + "=" * CHART_WIDTH)
    print(title.center(CHART_WIDTH).rstrip())
    print("=" * CHART_WIDTH)
    print_gantt_chart(timeline)

    print(f"\n{'Process':<10}{'Arrival':>8}{'Burst':>8}"
          f"{'Completion':>12}{'Turnaround':>12}{'Waiting':>9}")
    total_waiting = total_turnaround = 0
    for p in processes:
        turnaround = completion[p.pid] - p.arrival  # finish - arrival
        waiting = turnaround - p.burst              # time spent not running
        total_turnaround += turnaround
        total_waiting += waiting
        print(f"{p.pid:<10}{p.arrival:>8}{p.burst:>8}"
              f"{completion[p.pid]:>12}{turnaround:>12}{waiting:>9}")

    average_waiting = total_waiting / len(processes)
    average_turnaround = total_turnaround / len(processes)
    print(f"\nAverage Waiting Time    : {average_waiting:.2f}")
    print(f"Average Turnaround Time : {average_turnaround:.2f}")
    return average_waiting, average_turnaround


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

def read_int(prompt, minimum, maximum=None):
    """Ask until the user types a whole number within the allowed range."""
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("  Invalid input: please enter a whole number.")
            continue
        if value < minimum or (maximum is not None and value > maximum):
            limit = f"at least {minimum}" if maximum is None else f"from {minimum} to {maximum}"
            print(f"  Invalid input: the value must be {limit}.")
            continue
        return value


def main():
    print("=== CPU Scheduling Simulator ===")
    count = read_int("Enter number of processes: ", 1)

    processes = []
    for i in range(1, count + 1):
        print(f"\nProcess P{i}")
        arrival = read_int("  Arrival time: ", 0)
        burst = read_int("  Burst time  : ", 1)
        processes.append(Process(f"P{i}", arrival, burst))

    print("\nChoose an algorithm:")
    print("  1. First Come First Serve (non-preemptive)")
    print("  2. Shortest Job First (non-preemptive)")
    print("  3. Shortest Remaining Time First (preemptive SJF)")
    print("  4. Round Robin (preemptive)")
    print("  5. Run all and compare")
    choice = read_int("Enter choice (1-5): ", 1, 5)

    # The time quantum is only needed when Round Robin is going to run.
    quantum = read_int("Enter time quantum: ", 1) if choice in (4, 5) else None

    algorithms = {
        1: ("First Come First Serve (FCFS)", fcfs),
        2: ("Shortest Job First (Non-Preemptive SJF)", sjf),
        3: ("Shortest Remaining Time First (Preemptive SJF)", srtf),
        4: (f"Round Robin (Quantum = {quantum})",
            lambda procs: round_robin(procs, quantum)),
    }

    selected = algorithms if choice == 5 else [choice]
    summary = []
    for key in selected:
        title, algorithm = algorithms[key]
        summary.append((title, *print_results(title, processes, algorithm(processes))))

    if choice == 5:
        print("\n" + "=" * CHART_WIDTH)
        print("Comparison".center(CHART_WIDTH).rstrip())
        print("=" * CHART_WIDTH)
        print(f"{'Algorithm':<50}{'Avg Waiting':>14}{'Avg Turnaround':>16}")
        for title, waiting, turnaround in summary:
            print(f"{title:<50}{waiting:>14.2f}{turnaround:>16.2f}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nInput ended. Exiting.")
