"""
Utility functions for input/output operations, like saving results.
"""

import os
import json
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

def create_output_folder() -> str:
    """Creates a timestamped folder inside './outputs' and returns its path."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_path = os.path.join("outputs", timestamp)
    os.makedirs(folder_path, exist_ok=True)
    return folder_path

def save_results(output_path: str, results: dict):
    """
    Saves all simulation outputs to the specified folder.

    Args:
        output_path (str): The path to the output folder.
        results (dict): A dictionary containing all results to be saved,
                        including dataframes, figures, metrics, and narratives.
    """
    # Save dataframes
    if 'df_A' in results and isinstance(results['df_A'], pd.DataFrame):
        results['df_A'].to_csv(os.path.join(output_path, "df_A.csv"), index=False)
    if 'df_B' in results and isinstance(results['df_B'], pd.DataFrame):
        results['df_B'].to_csv(os.path.join(output_path, "df_B.csv"), index=False)
    if 'q_A' in results and isinstance(results['q_A'], pd.DataFrame):
        results['q_A'].to_csv(os.path.join(output_path, "q_A.csv"), index=False)
    if 'q_B' in results and isinstance(results['q_B'], pd.DataFrame):
        results['q_B'].to_csv(os.path.join(output_path, "q_B.csv"), index=False)
    if 'whatif_grid' in results and isinstance(results['whatif_grid'], pd.DataFrame):
        results['whatif_grid'].to_csv(os.path.join(output_path, "whatif_grid.csv"), index=False)

    # Save figures
    for fig_name, fig_obj in results.get('figures', {}).items():
        if fig_obj:
            fig_obj.savefig(os.path.join(output_path, f"{fig_name}.png"), 
                            bbox_inches='tight', facecolor='#0a0a1a')

    # Save summary JSON
    summary = {
        'params': results.get('params', {}),
        'metrics_A': results.get('metrics_A', {}),
        'metrics_B': results.get('metrics_B', {})
    }
    with open(os.path.join(output_path, "summary.json"), 'w') as f:
        json.dump(summary, f, indent=4)

    # Save narrative
    if 'narrative' in results:
        with open(os.path.join(output_path, "narrative.txt"), 'w', encoding='utf-8') as f:
            f.write(results['narrative'])

    return os.listdir(output_path)
