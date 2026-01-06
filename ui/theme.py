"""
CSS and style helpers for the Persona 5 Royal‑inspired red/black theme.
"""

import streamlit as st


def apply_theme():
    """
    Apply a Persona 5 Royal–inspired theme:
    - Dominant red (#E60012), black background, white text
    - Gold accents for highlights
    """
    # Inject a div for a subtle diagonal "slash" accent
    st.markdown('<div class="p5-night"><div class="p5_slash"></div></div>', unsafe_allow_html=True)

    custom_css = """
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700&family=Roboto:wght@300;400;700&display=swap');

        :root {
            --p5-red: #E60012;
            --p5-red-soft: #ff1744;
            --p5-black: #050509;
            --p5-black-soft: #121212;
            --p5-white: #FFFFFF;
            --p5-gold: #F5C518;
            --p5-grey: #D0D0D0;
        }

        /* Main body and background */
        body {
            color: var(--p5-grey);
            background-color: var(--p5-black);
        }

        .stApp {
            background:
                linear-gradient(135deg, rgba(230, 0, 18, 0.25), transparent 55%),
                radial-gradient(circle at 0% 0%, rgba(245, 197, 24, 0.12), transparent 55%),
                linear-gradient(160deg, #000000 0%, #151515 60%, #000000 100%);
            overflow: hidden;
            font-family: 'Roboto', sans-serif;
        }

        /* Diagonal red slash accent (subtle) */
        .p5-night {
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: -1;
        }

        .p5_slash {
            position: absolute;
            left: -10%;
            top: 10%;
            width: 140%;
            height: 35%;
            background: linear-gradient(135deg, rgba(230, 0, 18, 0.9), rgba(230, 0, 18, 0.2));
            clip-path: polygon(0 20%, 80% 0, 100% 80%, 10% 100%);
            opacity: 0.4;
        }

        /* Sidebar styling */
        .st-emotion-cache-16txtl3 {
            background-color: rgba(5, 5, 9, 0.95);
            border-right: 2px solid var(--p5-red);
            backdrop-filter: blur(6px);
        }

        /* Title and headers */
        h1, h2, h3 {
            font-family: 'Montserrat', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--p5-white);
            text-shadow:
                2px 2px 0 #000000,
                -2px -2px 0 rgba(0, 0, 0, 0.7);
        }

        h1 {
            border-left: 6px solid var(--p5-red);
            padding-left: 0.6rem;
        }

        /* Buttons */
        .stButton>button {
            border: 2px solid var(--p5-red);
            border-radius: 999px;
            color: var(--p5-white);
            background: linear-gradient(135deg, var(--p5-red), var(--p5-red-soft));
            padding: 0.45rem 1.4rem;
            transition: transform 0.15s ease-out, box-shadow 0.15s ease-out, filter 0.15s ease-out;
            font-family: 'Montserrat', sans-serif;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            box-shadow: 0 0 0 1px #000000, 0 8px 18px rgba(0, 0, 0, 0.7);
        }

        .stButton>button:hover {
            filter: brightness(1.05);
            transform: translateY(-1px) scale(1.02);
            box-shadow: 0 0 0 2px var(--p5-gold), 0 10px 22px rgba(0, 0, 0, 0.9);
        }

        .stButton>button:active {
            transform: translateY(0);
            box-shadow: 0 0 0 1px var(--p5-red), 0 4px 10px rgba(0, 0, 0, 0.8);
        }

        /* Metric cards (KPIs) */
        .st-emotion-cache-1r6slb0 {
            border: 1px solid rgba(230, 0, 18, 0.65);
            border-radius: 10px;
            background:
                linear-gradient(135deg, rgba(230, 0, 18, 0.25), rgba(0, 0, 0, 0.9));
            padding: 1rem;
            text-align: center;
            box-shadow: 0 12px 26px rgba(0, 0, 0, 0.8);
        }

        .st-emotion-cache-1r6slb0 .stMetricLabel {
             color: var(--p5-grey);
             text-transform: uppercase;
             letter-spacing: 0.08em;
             font-size: 0.75rem;
        }

        .st-emotion-cache-1r6slb0 .stMetricValue {
            color: var(--p5-white);
            font-size: 2.1em;
        }

        .st-emotion-cache-1r6slb0 .stMetricDelta {
            color: var(--p5-gold);
            font-weight: 700;
        }

        /* Tabs */
        .st-emotion-cache-t93z4b button {
            color: var(--p5-grey);
            border-radius: 0;
            border-bottom: 2px solid transparent;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }

        .st-emotion-cache-t93z4b button[aria-selected="true"] {
            background-color: rgba(230, 0, 18, 0.14);
            color: var(--p5-white);
            border-bottom: 3px solid var(--p5-red);
        }

        /* Expander */
        .st-emotion-cache-p5msec {
            border: 1px solid rgba(245, 197, 24, 0.7);
            border-radius: 10px;
            background-color: rgba(5, 5, 9, 0.85);
        }

        .st-emotion-cache-p5msec summary {
            color: var(--p5-gold);
            font-family: 'Montserrat', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }
    """
    st.markdown(f'<style>{custom_css}</style>', unsafe_allow_html=True)
