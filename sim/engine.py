"""
Core simulation engine for the Truck Queue Simulation using SimPy.
"""

import simpy
import random
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple

# --- Data Collection Structures ---
event_log: List[Dict[str, Any]] = []
q_log: List[Dict[str, Any]] = []


def truck_process(env: simpy.Environment, truck_id: int, dock: simpy.Resource, min_loading: int, max_loading: int):
    """Simulates a single truck's journey: arrival, queuing, loading, and departure."""
    arrival_time = env.now

    with dock.request() as request:
        yield request
        start_loading = env.now
        waiting_time = start_loading - arrival_time

        loading_duration = random.uniform(min_loading, max_loading)
        yield env.timeout(loading_duration)

        finish_time = env.now
        system_time = finish_time - arrival_time

        event_log.append({
            'truck_id': f"Truck-{truck_id}",
            'arrival_time': arrival_time,
            'start_loading': start_loading,
            'finish_time': finish_time,
            'waiting_time': waiting_time,
            'system_time': system_time,
            'loading_duration': loading_duration,
        })

def truck_generator(env: simpy.Environment, dock: simpy.Resource, min_interarrival: int, max_interarrival: int, min_loading: int, max_loading: int):
    """Generates trucks at random intervals."""
    truck_count = 0
    while True:
        yield env.timeout(random.uniform(min_interarrival, max_interarrival))
        truck_count += 1
        env.process(truck_process(env, truck_count, dock, min_loading, max_loading))

def queue_monitor(env: simpy.Environment, dock: simpy.Resource, monitor_every: int):
    """Monitors the state of the queue and service at regular intervals."""
    while True:
        q_log.append({
            'time': env.now,
            'in_service': dock.count,
            'in_queue': len(dock.queue),
            'in_system': dock.count + len(dock.queue)
        })
        yield env.timeout(monitor_every)

def calculate_metrics(df_events: pd.DataFrame, sim_time: int, num_docks: int) -> Dict[str, Any]:
    """Calculates performance metrics from the event log."""
    if df_events.empty:
        return {
            'avg_wait': 0, 'max_wait': 0, 'p95_wait': 0,
            'avg_system_time': 0, 'utilization': 0,
            'total_trucks': 0, 'throughput_per_hour': 0
        }

    # Calculate total service time from the simulation data
    total_service_time = df_events['loading_duration'].sum()
    
    # Total available service time
    total_available_time = sim_time * num_docks

    # Utilization
    utilization = (total_service_time / total_available_time) if total_available_time > 0 else 0

    metrics = {
        'avg_wait': df_events['waiting_time'].mean(),
        'max_wait': df_events['waiting_time'].max(),
        'p95_wait': df_events['waiting_time'].quantile(0.95),
        'avg_system_time': df_events['system_time'].mean(),
        'utilization': utilization,
        'total_trucks': len(df_events),
        'throughput_per_hour': len(df_events) / (sim_time / 60)
    }
    return metrics

def run_simulation(sim_time: int, num_docks: int, min_interarrival: int, max_interarrival: int, 
                   min_loading: int, max_loading: int, random_seed: int, monitor_every: int) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Runs a single simulation scenario and returns results."""
    # Reset logs for each run
    global event_log, q_log
    event_log = []
    q_log = []

    random.seed(random_seed)
    np.random.seed(random_seed)

    env = simpy.Environment()
    dock = simpy.Resource(env, capacity=num_docks)
    env.process(truck_generator(env, dock, min_interarrival, max_interarrival, min_loading, max_loading))
    env.process(queue_monitor(env, dock, monitor_every))
    env.run(until=sim_time)

    df_events = pd.DataFrame(event_log)
    df_q = pd.DataFrame(q_log)

    metrics = calculate_metrics(df_events, sim_time, num_docks)

    return df_events, df_q, metrics
