# Lab Exam 2: CPU Scheduling and Banker's Algorithm

Two console programs written in Python that simulate CPU scheduling and use the
Banker's Algorithm to check whether a system is in a safe state.

**Source code:** https://github.com/Fuz7/Lab_Exam_2_Banker-s-Algorithm

## Requirements

Python 3.8 or newer. No extra packages are needed.

## Files

| File | Description |
| --- | --- |
| `cpu_scheduling.py` | CPU scheduling simulator |
| `bankers_algorithm.py` | Banker's Algorithm safety check |
| `samples/scheduling_input.txt` | Sample input for the scheduler |
| `samples/scheduling_output.txt` | Console output for that input |
| `samples/bankers_output.txt` | Sample Banker's Algorithm output (safe and unsafe) |

## CPU Scheduling

```bash
python3 cpu_scheduling.py
```

On Windows, use `python` instead of `python3`.

Enter the number of processes, then each arrival time and burst time, then pick
an algorithm:

| Choice | Algorithm | Type |
| --- | --- | --- |
| 1 | First Come First Serve (FCFS) | Non-preemptive |
| 2 | Shortest Job First (SJF) | Non-preemptive |
| 3 | Shortest Remaining Time First (SRTF) | Preemptive |
| 4 | Round Robin (RR) | Preemptive |
| 5 | Run all four and compare | |

The time quantum is asked only for choices 4 and 5. The program shows a Gantt
chart, a table for each process, the average waiting time and the average
turnaround time.

To run it with the sample input:

```bash
python3 cpu_scheduling.py < samples/scheduling_input.txt
```

Redirected input is not echoed on screen, so the prompts appear without the typed
values. `samples/scheduling_output.txt` shows them as in an interactive run.

The sample input holds one value per line, in this order: number of processes (4),
the arrival and burst time of each process (0 7, 2 4, 4 1, 5 4), the menu choice
(5) and the time quantum (2).

### Rules used

* Turnaround Time = Completion Time - Arrival Time
* Waiting Time = Turnaround Time - Burst Time
* `IDLE` in the Gantt chart means no process was ready.
* Ties: FCFS follows input order. SJF and SRTF prefer the earlier arrival, then
  input order.
* Round Robin: a process that arrives during a time slice enters the ready queue
  before the preempted process.
* Context switching time is taken as zero.

## Banker's Algorithm

```bash
python3 bankers_algorithm.py
```

Enter the number of processes, the number of resources, the Allocation matrix,
the Maximum matrix and the Available resources. Type each row on one line with
values separated by spaces, for example `0 1 0`.

The program computes `Need = Maximum - Allocation`, shows each step of the safety
check, states whether the system is **safe** or **unsafe**, and prints the safe
sequence if one exists. A safe state can have more than one safe sequence; this
program scans the processes in order, starting from P0, and reports the first one
it finds.
# Lab_Exam_2_Banker-s-Algorithm
# Lab_Exam_2_Banker-s-Algorithm
# Lab_Exam_2_Banker-s-Algorithm
