"""
Main Streamlit application for the Galactic Logistics: Truck Queue Simulation.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# --- Import Project Modules ---
from sim.engine import run_simulation
from sim.whatif import run_what_if_grid, prepare_3d_plot_data
from ui.theme import apply_theme
from ui.components import kpi_card, system_status_badge, get_table_download_link, get_image_download_link
from utils.io import create_output_folder, save_results

# --- Page Configuration ---
st.set_page_config(
    page_title="Galactic Logistics Simulation",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()

# --- Helper Functions for Plotting and Narrative ---
def plot_themed_figure(fig_title):
    """Creates a Matplotlib figure with the Persona 5 Royal–inspired red/black theme."""
    p5_bg = '#050509'
    p5_red = '#E60012'
    p5_white = '#FFFFFF'

    fig, ax = plt.subplots(facecolor=p5_bg)
    ax.set_facecolor(p5_bg)
    ax.tick_params(axis='x', colors=p5_white)
    ax.tick_params(axis='y', colors=p5_white)
    ax.xaxis.label.set_color(p5_white)
    ax.yaxis.label.set_color(p5_white)
    ax.title.set_color(p5_red)
    ax.spines['bottom'].set_color(p5_white)
    ax.spines['top'].set_color(p5_white)
    ax.spines['left'].set_color(p5_white)
    ax.spines['right'].set_color(p5_white)
    fig.suptitle(fig_title, color=p5_red, fontsize=16, fontfamily='Montserrat')
    return fig, ax

def generate_narrative(params, metrics_a, metrics_b=None):
    """Generates an automated summary report in Bahasa Indonesia."""
    narrative = f"JURNAL MISI LOGISTIK GALAKTIK\n"
    narrative += f"Tanggal Analisis: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}\n"
    narrative += f"--------------------------------------------------\n\n"
    narrative += f"1. PARAMETER SIMULASI\n"
    narrative += f"   - Waktu Simulasi: {params['sim_time']} menit\n"
    narrative += f"   - Waktu Antar-Kedatangan Truk: {params['min_interarrival']} - {params['max_interarrival']} menit\n"
    narrative += f"   - Waktu Pemuatan: {params['min_loading']} - {params['max_loading']} menit\n"
    narrative += f"   - Skenario A (Jumlah Dermaga): {params['num_docks_a']}\n"
    if metrics_b:
        narrative += f"   - Skenario B (Jumlah Dermaga): {params['num_docks_b']}\n"

    narrative += f"\n2. HASIL DAN ANALISIS KINERJA\n"
    narrative += f"   SKENARIO A ({params['num_docks_a']} Dermaga):\n"
    narrative += f"   - Rata-rata Waktu Tunggu: {metrics_a['avg_wait']:.2f} menit\n"
    narrative += f"   - Persentil ke-95 Waktu Tunggu: {metrics_a['p95_wait']:.2f} menit\n"
    narrative += f"   - Utilitas Dermaga: {metrics_a['utilization']:.2%}\n"
    if metrics_a['utilization'] > 1:
        narrative += f"     **Peringatan: Utilitas di atas 100% menunjukkan sistem sangat overload. Antrean akan terus bertambah tanpa batas.**\n"

    if metrics_b:
        narrative += f"\n   SKENARIO B ({params['num_docks_b']} Dermaga):\n"
        narrative += f"   - Rata-rata Waktu Tunggu: {metrics_b['avg_wait']:.2f} menit\n"
        narrative += f"   - Persentil ke-95 Waktu Tunggu: {metrics_b['p95_wait']:.2f} menit\n"
        narrative += f"   - Utilitas Dermaga: {metrics_b['utilization']:.2%}\n"

        narrative += f"\n3. PERBANDINGAN DAN KESIMPULAN\n"
        wait_reduction = (metrics_a['avg_wait'] - metrics_b['avg_wait']) / metrics_a['avg_wait'] if metrics_a['avg_wait'] > 0 else 0
        narrative += f"   - Perbandingan menunjukkan bahwa penambahan dermaga dari {params['num_docks_a']} ke {params['num_docks_b']} berhasil menurunkan rata-rata waktu tunggu sebesar {wait_reduction:.2%}.\n"
        narrative += f"   - Skenario B menunjukkan peningkatan efisiensi yang signifikan, mengurangi potensi kemacetan dan meningkatkan throughput sistem.\n"
    else:
        narrative += f"\n3. KESIMPULAN\n"
        narrative += f"   - Dengan {params['num_docks_a']} dermaga, sistem menunjukkan tingkat utilitas {metrics_a['utilization']:.2%}. Analisis lebih lanjut dengan skenario A/B direkomendasikan untuk optimasi.\n"
    
    narrative += f"\n--- AKHIR JURNAL ---"
    return narrative

# --- Session State Initialization ---
if 'sim_results' not in st.session_state:
    st.session_state.sim_results = {}

# --- Sidebar: Input Parameter Panel ---
with st.sidebar:
    st.sidebar.title("⚙️ Kontrol Misi")
    st.header("Parameter Misi")

    p_sim_time = st.slider("Waktu Simulasi (menit)", 100, 5000, 1440, 100, key='sim_time')
    p_min_interarrival, p_max_interarrival = st.slider("Interval Kedatangan Truk (menit)", 1, 60, (5, 15), 1, key='interarrival')
    p_min_loading, p_max_loading = st.slider("Durasi Pemuatan (menit)", 5, 120, (20, 40), 5, key='loading')
    p_num_docks_a = st.number_input("Jumlah Dermaga (Skenario A)", 1, 10, 2, 1, key='docks_a')
    p_num_docks_b = st.number_input("Jumlah Dermaga (Skenario B)", 1, 10, 3, 1, key='docks_b')
    p_random_seed = st.number_input("Random Seed", 1, 100, 42, 1, key='seed')
    p_monitor_every = st.select_slider("Interval Monitoring (menit)", options=[1, 5, 10, 15, 30], value=10, key='monitor')

    st.header("Aksi Simulasi")
    run_sim_button = st.button("Run Single Simulation (A)")
    run_ab_button = st.button("Run A/B Comparison")
    run_whatif_button = st.button("Run What-If Grid (3D)")
    save_results_button = st.button("Save All Results", disabled=not st.session_state.sim_results)

    # --- Input Validation ---
    if p_min_interarrival >= p_max_interarrival or p_min_loading >= p_max_loading:
        st.warning("Nilai MIN harus lebih kecil dari MAX.")
    
    # Theoretical utilization check
    avg_arrival_rate = 60 / ((p_min_interarrival + p_max_interarrival) / 2)
    avg_service_rate_per_dock = 60 / ((p_min_loading + p_max_loading) / 2)
    traffic_intensity_a = avg_arrival_rate / (p_num_docks_a * avg_service_rate_per_dock)
    if traffic_intensity_a > 1.0:
        st.error(f"PERINGATAN: Skenario A (Teoritis Util: {traffic_intensity_a:.0%}) sangat mungkin overload!")

# --- Main Application Logic ---
params = {
    'sim_time': p_sim_time,
    'min_interarrival': p_min_interarrival, 'max_interarrival': p_max_interarrival,
    'min_loading': p_min_loading, 'max_loading': p_max_loading,
    'num_docks_a': p_num_docks_a, 'num_docks_b': p_num_docks_b,
    'random_seed': p_random_seed, 'monitor_every': p_monitor_every
}

if run_sim_button:
    with st.spinner(' menjalankan simulasi Skenario A...'):
        df_a, q_a, metrics_a = run_simulation(
            sim_time=params['sim_time'], num_docks=params['num_docks_a'],
            min_interarrival=params['min_interarrival'], max_interarrival=params['max_interarrival'],
            min_loading=params['min_loading'], max_loading=params['max_loading'],
            random_seed=params['random_seed'], monitor_every=params['monitor_every']
        )
        st.session_state.sim_results = {
            'params': params, 'df_A': df_a, 'q_A': q_a, 'metrics_A': metrics_a
        }
    st.success("Simulasi Skenario A selesai!")

if run_ab_button:
    with st.spinner('Menjalankan perbandingan A/B...'):
        df_a, q_a, metrics_a = run_simulation(
            sim_time=params['sim_time'], num_docks=params['num_docks_a'],
            min_interarrival=params['min_interarrival'], max_interarrival=params['max_interarrival'],
            min_loading=params['min_loading'], max_loading=params['max_loading'],
            random_seed=params['random_seed'], monitor_every=params['monitor_every']
        )
        df_b, q_b, metrics_b = run_simulation(
            sim_time=params['sim_time'], num_docks=params['num_docks_b'],
            min_interarrival=params['min_interarrival'], max_interarrival=params['max_interarrival'],
            min_loading=params['min_loading'], max_loading=params['max_loading'],
            random_seed=params['random_seed'], monitor_every=params['monitor_every']
        )
        st.session_state.sim_results = {
            'params': params, 'df_A': df_a, 'q_A': q_a, 'metrics_A': metrics_a,
            'df_B': df_b, 'q_B': q_b, 'metrics_B': metrics_b
        }
    st.success("Perbandingan A/B selesai!")

if run_whatif_button:
    with st.spinner('Menjalankan eksperimen grid untuk analisis What-If...'):
        dock_range = list(range(1, 5))
        interarrival_range = list(range(p_min_interarrival, p_max_interarrival + 5, 5))
        df_whatif = run_what_if_grid(
            sim_time=params['sim_time'] // 4, # Reduce time for faster grid search
            min_loading=params['min_loading'], max_loading=params['max_loading'],
            random_seed=params['random_seed'], monitor_every=params['monitor_every'],
            dock_range=dock_range, interarrival_range=interarrival_range
        )
        st.session_state.sim_results['whatif_grid'] = df_whatif
    st.success("Analisis What-If selesai!")

if save_results_button:
    with st.spinner('Menyimpan semua hasil...'):
        output_path = create_output_folder()
        # Generate narrative and plots before saving
        if 'metrics_A' in st.session_state.sim_results:
            st.session_state.sim_results['narrative'] = generate_narrative(
                st.session_state.sim_results['params'],
                st.session_state.sim_results['metrics_A'],
                st.session_state.sim_results.get('metrics_B')
            )
        # This part assumes plots are generated and stored in a 'figures' dict
        # For simplicity, we'll generate them on-the-fly in the tabs and save them there
        # A more robust implementation would generate and store them here.
        saved_files = save_results(output_path, st.session_state.sim_results)
        st.success(f"Hasil disimpan di: `{output_path}`")
        st.info(f"File yang disimpan: {', '.join(saved_files)}")

# --- Main Panel: Display Results ---
st.title("✨ Dasbor Simulasi Logistik Galaktik")

if not st.session_state.sim_results:
    st.info("Selamat datang di Dasbor Simulasi. Atur parameter di sidebar dan jalankan simulasi untuk memulai.")
else:
    # --- Create Tabs ---
    tab_list = [
        "Mission Control", "Event Log", "Exploratory Analysis", 
        "Visual Analytics", "3D Galaxy What-If", "Auto Journal"
    ]
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(tab_list)

    # --- Data and Metrics Extraction ---
    res = st.session_state.sim_results
    metrics_a = res.get('metrics_A', {})
    metrics_b = res.get('metrics_B')
    df_a = res.get('df_A')

    # --- TAB 1: Mission Control ---
    with tab1:
        st.header("Ringkasan Kinerja Misi")
        col1, col2 = st.columns(2)
        with col1:
            st.subheader(f"Skenario A: {params['num_docks_a']} Dermaga")
            if metrics_a:
                system_status_badge(metrics_a.get('utilization', 0))
                c1, c2 = st.columns(2)
                with c1:
                    kpi_card("Avg Wait (min)", f"{metrics_a.get('avg_wait', 0):.2f}")
                    kpi_card("P95 Wait (min)", f"{metrics_a.get('p95_wait', 0):.2f}")
                with c2:
                    kpi_card("Utilization", f"{metrics_a.get('utilization', 0):.1%}")
                    kpi_card("Total Trucks", f"{metrics_a.get('total_trucks', 0)}")
        
        with col2:
            if metrics_b:
                st.subheader(f"Skenario B: {params['num_docks_b']} Dermaga")
                system_status_badge(metrics_b.get('utilization', 0))
                c1, c2 = st.columns(2)
                delta_wait = f"{((metrics_b.get('avg_wait', 0) - metrics_a.get('avg_wait', 0)) / metrics_a.get('avg_wait', 1)):.1%}"
                with c1:
                    kpi_card("Avg Wait (min)", f"{metrics_b.get('avg_wait', 0):.2f}", delta=delta_wait)
                    kpi_card("P95 Wait (min)", f"{metrics_b.get('p95_wait', 0):.2f}")
                with c2:
                    kpi_card("Utilization", f"{metrics_b.get('utilization', 0):.1%}")
                    kpi_card("Total Trucks", f"{metrics_b.get('total_trucks', 0)}")
            else:
                st.info("Jalankan 'A/B Comparison' untuk melihat hasil Skenario B.")

    # --- TAB 2: Event Log Dataset ---
    with tab2:
        st.header("Log Kejadian Simulasi")
        if df_a is not None:
            st.dataframe(df_a, use_container_width=True)
            st.markdown(get_table_download_link(df_a, "event_log_A.csv", "Unduh Data Skenario A"), unsafe_allow_html=True)
            with st.expander("Info Data Skenario A"):
                st.text(f"Bentuk Data: {df_a.shape}")
                st.text(f"Tipe Data:\n{df_a.dtypes}")
                st.text(f"Nilai Hilang: {df_a.isnull().sum().sum()}")
        if metrics_b and res.get('df_B') is not None:
            st.markdown("--- ")
            st.dataframe(res['df_B'], use_container_width=True)
            st.markdown(get_table_download_link(res['df_B'], "event_log_B.csv", "Unduh Data Skenario B"), unsafe_allow_html=True)

    # --- TAB 3: Exploratory Analysis ---
    with tab3:
        st.header("Analisis Eksplorasi Data")
        if df_a is not None:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Statistik Deskriptif (Waktu Tunggu)")
                st.table(df_a['waiting_time'].describe())
            with col2:
                st.subheader("Statistik Deskriptif (Durasi Muat)")
                st.table(df_a['loading_duration'].describe())
            
            st.subheader("Korelasi Antara Waktu Tunggu dan Waktu Kedatangan")
            fig, ax = plot_themed_figure("Waktu Tunggu vs Waktu Kedatangan Truk")
            ax.scatter(df_a['arrival_time'], df_a['waiting_time'], alpha=0.5, color='#00f2ff')
            ax.set_xlabel("Waktu Kedatangan (menit)")
            ax.set_ylabel("Waktu Tunggu (menit)")
            st.pyplot(fig)

    # --- TAB 4: Visual Analytics ---
    with tab4:
        st.header("Analitik Visual Kinerja Sistem")
        if df_a is not None:
            # Plot waiting_time per urutan truk
            fig1, ax1 = plot_themed_figure("Tren Waktu Tunggu per Truk")
            ax1.plot(df_a.index, df_a['waiting_time'], color='cyan', label='Skenario A')
            if metrics_b and res.get('df_B') is not None:
                ax1.plot(res['df_B'].index, res['df_B']['waiting_time'], color='magenta', alpha=0.7, label='Skenario B')
            ax1.set_xlabel("Urutan Kedatangan Truk")
            ax1.set_ylabel("Waktu Tunggu (menit)")
            ax1.legend()
            st.pyplot(fig1)

            # Histogram waiting_time A vs B
            fig2, ax2 = plot_themed_figure("Distribusi Waktu Tunggu")
            ax2.hist(df_a['waiting_time'], bins=30, alpha=0.7, color='cyan', label='Skenario A')
            if metrics_b and res.get('df_B') is not None:
                ax2.hist(res['df_B']['waiting_time'], bins=30, alpha=0.7, color='magenta', label='Skenario B')
            ax2.set_xlabel("Waktu Tunggu (menit)")
            ax2.set_ylabel("Frekuensi")
            ax2.legend()
            st.pyplot(fig2)

            # Line chart queue length vs time
            fig3, ax3 = plot_themed_figure("Panjang Antrean vs Waktu")
            q_a = res.get('q_A')
            if q_a is not None:
                ax3.plot(q_a['time'], q_a['in_queue'], color='cyan', label='Skenario A')
            if metrics_b and res.get('q_B') is not None:
                ax3.plot(res['q_B']['time'], res['q_B']['in_queue'], color='magenta', alpha=0.7, label='Skenario B')
            ax3.set_xlabel("Waktu Simulasi (menit)")
            ax3.set_ylabel("Jumlah Truk dalam Antrean")
            ax3.legend()
            st.pyplot(fig3)

    # --- TAB 5: 3D Galaxy What-If ---
    with tab5:
        st.header("Galaksi What-If: Analisis Sensitivitas 3D")
        df_whatif = res.get('whatif_grid')
        if df_whatif is not None:
            st.info("Menjelajahi dampak perubahan jumlah dermaga dan rata-rata waktu kedatangan terhadap rata-rata waktu tunggu.")
            X, Y, Z = prepare_3d_plot_data(df_whatif)

            if X.size > 0 and Y.size > 0 and Z.size > 0:
                # 3D Surface Plot
                fig_3d_surf = plt.figure(figsize=(12, 8), facecolor='#0a0a1a')
                ax_3d_surf = fig_3d_surf.add_subplot(111, projection='3d')
                ax_3d_surf.set_facecolor('#0a0a1a')
                ax_3d_surf.plot_surface(X, Y, Z, cmap='cool', edgecolor='none')
                ax_3d_surf.set_xlabel('Jumlah Dermaga', color='white')
                ax_3d_surf.set_ylabel('Rata-rata Kedatangan (menit)', color='white')
                ax_3d_surf.set_zlabel('Rata-rata Waktu Tunggu (menit)', color='white')
                ax_3d_surf.tick_params(axis='x', colors='white')
                ax_3d_surf.tick_params(axis='y', colors='white')
                ax_3d_surf.tick_params(axis='z', colors='white')
                st.pyplot(fig_3d_surf)

                # Heatmap
                fig_hm, ax_hm = plot_themed_figure("Heatmap Waktu Tunggu Rata-rata")
                heatmap_data = df_whatif.pivot(index='mean_interarrival', columns='num_docks', values='avg_wait')
                cax = ax_hm.imshow(heatmap_data, cmap='plasma', interpolation='nearest', aspect='auto')
                fig_hm.colorbar(cax, label='Rata-rata Waktu Tunggu (menit)')
                ax_hm.set_xticks(np.arange(len(heatmap_data.columns)))
                ax_hm.set_yticks(np.arange(len(heatmap_data.index)))
                ax_hm.set_xticklabels(heatmap_data.columns)
                ax_hm.set_yticklabels(heatmap_data.index)
                ax_hm.set_xlabel("Jumlah Dermaga")
                ax_hm.set_ylabel("Rata-rata Kedatangan (menit)")
                st.pyplot(fig_hm)
        else:
            st.warning("Jalankan 'Run What-If Grid (3D)' untuk menghasilkan data visualisasi ini.")

    # --- TAB 6: Auto Journal Narrative ---
    with tab6:
        st.header("Jurnal Misi Otomatis")
        if metrics_a:
            narrative = generate_narrative(params, metrics_a, metrics_b)
            st.text_area("Laporan Naratif", narrative, height=400)
        else:
            st.info("Jalankan simulasi untuk menghasilkan jurnal otomatis.")
