"""
Functions for running what-if analysis (grid experiments) and preparing data for 3D plots.
"""

import numpy as np
import pandas as pd
from .engine import run_simulation

def run_what_if_grid(sim_time, min_loading, max_loading, random_seed, monitor_every, 
                       dock_range, interarrival_range):
    """
    Runs a grid experiment over a range of dock numbers and inter-arrival times.

    Args:
        sim_time (int): Total simulation time.
        min_loading (int): Minimum loading time.
        max_loading (int): Maximum loading time.
        random_seed (int): Seed for random number generation.
        monitor_every (int): Interval for monitoring queue state.
        dock_range (list): List of numbers of docks to test (e.g., [1, 2, 3, 4]).
        interarrival_range (list): List of mean inter-arrival times to test.

    Returns:
        pd.DataFrame: A DataFrame containing the results (docks, interarrival, avg_wait).
    """
    results = []
    total_runs = len(dock_range) * len(interarrival_range)
    run_count = 0

    for docks in dock_range:
        for arrival_mean in interarrival_range:
            run_count += 1
            print(f"Running experiment {run_count}/{total_runs}: Docks={docks}, Arrival Mean={arrival_mean}")
            
            # Assuming inter-arrival is a range around the mean, e.g., mean +/- 20%
            min_interarrival = max(1, arrival_mean * 0.8)
            max_interarrival = arrival_mean * 1.2

            _, _, metrics = run_simulation(
                sim_time=sim_time,
                num_docks=docks,
                min_interarrival=min_interarrival,
                max_interarrival=max_interarrival,
                min_loading=min_loading,
                max_loading=max_loading,
                random_seed=random_seed,
                monitor_every=monitor_every
            )
            results.append({
                'num_docks': docks,
                'mean_interarrival': arrival_mean,
                'avg_wait': metrics.get('avg_wait', 0)
            })
    
    return pd.DataFrame(results)

def prepare_3d_plot_data(df_whatif: pd.DataFrame):
    """
    Prepares data for 3D surface and scatter plots from the what-if grid results.

    Args:
        df_whatif (pd.DataFrame): DataFrame from run_what_if_grid.

    Returns:
        tuple: X, Y, Z coordinates for plotting.
    """
    if df_whatif.empty:
        return np.array([]), np.array([]), np.array([])

    X = df_whatif['num_docks'].unique()
    Y = df_whatif['mean_interarrival'].unique()
    X, Y = np.meshgrid(X, Y)
    
    # Pivot the table to get Z values in the correct shape
    pivot_df = df_whatif.pivot(index='mean_interarrival', columns='num_docks', values='avg_wait')
    Z = pivot_df.values

    return X, Y, Z
