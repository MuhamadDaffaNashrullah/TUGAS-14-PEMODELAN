"""
Reusable UI components for the Streamlit application.
"""

import streamlit as st
import pandas as pd
import base64
from io import BytesIO

def kpi_card(label, value, delta=None, delta_color="normal", help_text=""):
    """Displays a single KPI metric in a styled card."""
    st.metric(label=label, value=value, delta=delta, delta_color=delta_color, help=help_text)

def system_status_badge(utilization: float):
    """Displays a status badge based on the system's utilization rate."""
    if utilization > 0.95:
        st.error("STATUS: OVERLOADED", icon="🚨")
    elif utilization > 0.75:
        st.warning("STATUS: HIGH TRAFFIC", icon="⚠️")
    elif utilization > 0.4:
        st.success("STATUS: STABLE", icon="✅")
    else:
        st.info("STATUS: UNDERUTILIZED", icon="ℹ️")

def get_table_download_link(df: pd.DataFrame, filename: str, link_text: str) -> str:
    """
    Generates a link to download a Pandas DataFrame as a CSV.
    
    Args:
        df (pd.DataFrame): The DataFrame to download.
        filename (str): The desired filename for the downloaded file.
        link_text (str): The text to display for the link.

    Returns:
        str: An HTML anchor tag for the download link.
    """
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()  # some strings <-> bytes conversions necessary here
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{link_text}</a>'
    return href

def get_image_download_link(fig, filename: str, link_text: str):
    """
    Generates a link to download a Matplotlib figure.

    Args:
        fig: The Matplotlib figure object.
        filename (str): The desired filename for the downloaded file.
        link_text (str): The text for the download link.

    Returns:
        str: An HTML anchor tag for the download link.
    """
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor='#0a0a1a')
    buf.seek(0)
    b64 = base64.b64encode(buf.getvalue()).decode()
    href = f'<a href="data:image/png;base64,{b64}" download="{filename}">{link_text}</a>'
    return href
