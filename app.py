from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import io

from algoritma import iterative_factorial, run_experiment

DATA_PATH = Path(__file__).parent / "data" / "StudentsPerformance.csv"


@st.cache_data
def load_data(source):
    df = pd.read_csv(source)
    if df.shape[1] == 1 and "," in str(df.columns[0]):
        text = "\n".join([str(df.columns[0])] + df.iloc[:, 0].astype(str).tolist())
        df = pd.read_csv(io.StringIO(text))
    return df

st.set_page_config(page_title="Faktorial: Iterative vs Recursive", layout="wide")

st.title("Urutan Presentasi Kelompok: Faktorial Iterative vs Recursive")
st.write(
    "Menghitung banyaknya kemungkinan urutan presentasi n kelompok (n!) dan "
    "membandingkan running time algoritma iterative dengan recursive."
)

st.header("1. Jumlah kelompok")
file = st.file_uploader("Unggah StudentsPerformance.csv (opsional)", type="csv")

df = None
if file is not None:
    df = load_data(file)
    st.caption(f"Menggunakan dataset yang di-upload: {file.name}")
elif DATA_PATH.exists():
    df = load_data(DATA_PATH)
    st.caption(f"Menggunakan dataset bawaan: {DATA_PATH.name}")

if df is not None:
    st.write(f"Dataset: {len(df)} baris, {len(df.columns)} kolom.")
    st.write("Total nilai kosong:", int(df.isna().sum().sum()))
    column_df = list(df.columns)
    innate = column_df.index("race/ethnicity") if "race/ethnicity" in column_df else 0
    column_options = st.selectbox("Kolom yang dipakai sebagai kelompok", column_df, index=innate)
    n_group = int(df[column_options].nunique())
else:
    st.warning(
        f"Dataset bawaan tidak ditemukan di {DATA_PATH}. "
        "Unggah file CSV atau isi jumlah kelompok secara manual."
    )
    n_group = int(st.number_input("Jumlah kelompok (manual)", 1, 10000, 5))

st.metric("Jumlah kelompok (n)", n_group)
if n_group <= 20:
    st.success(f"{n_group}! = {iterative_factorial(n_group):,} kemungkinan urutan presentasi")
else:
    st.info(f"{n_group}! terlalu besar untuk ditampilkan penuh.")

st.header("2. Pengaturan eksperimen")
st.caption(
    "Jumlah kelompok di atas hanya menentukan kasus nyata (n!). Eksperimen running time "
    "memakai ukuran input terpisah yang jauh lebih besar agar perbedaan kedua algortima terlihat."
)
col1, col2, col3 = st.columns(3)
with col1:
    options = st.selectbox("Algoritma", ["Iterative", "Recursive", "Keduanya"])
with col2:
    n_max = int(st.number_input("Ukuran input maksimum (n)", 1, 10000, 1000))
with col3:
    dot = int(st.slider("Jumlah titik ukuran input", 2, 50, 20))
revision = int(st.slider("Pengulangan per pengukuran (median)", 1, 15, 5))

if st.button("Jalankan"):
    step = max(1, n_max // dot)
    size = sorted(set([1, n_max] + list(range(step, n_max + 1, step))))

    if options == "Keduanya":
        selected_algorithm  = ["Iterative", "Recursive"]
    elif options == "Iterative":
        selected_algorithm = ["Iterative"]
    else:
        selected_algorithm = ["Recursive"]

    with st.spinner("Mengukur running time..."):
        try:
            result = run_experiment(size, selected_algorithm, revision)
            st.session_state["tabel"] = pd.DataFrame(result)
        except RecursionError:
            st.error("Rekursi terlalu dalam untuk n ini. Turunkan nilai n maksimum.")
        except Exception as error:
            st.error(f"Terjadi error: {error}")

if "tabel" in st.session_state:
    tabel = st.session_state["tabel"].copy()
    if {"Iterative (ms)", "Recursive (ms)"} <= set(tabel.columns):
        tabel["Rasio Recursive/Iterative"] = tabel["Recursive (ms)"] / tabel["Iterative (ms)"]

    st.header("3. Tabel running time")
    st.dataframe(tabel, width="stretch")
    st.download_button("Unduh tabel (CSV)", tabel.to_csv(index=False), "hasil_running_time.csv")

    st.header("4. Grafik running time")
    picture, axis = plt.subplots(figsize=(9, 4.5))
    for column in tabel.columns:
        if column.endswith("(ms)"):
            axis.plot(tabel["n"], tabel[column], marker="o", label=column.replace(" (ms)", ""))
    axis.set_xlabel("Ukuran input (n)")
    axis.set_ylabel("Running time (ms)")
    axis.set_title("Running time faktorial: iterative vs recursive")
    axis.grid(True, alpha=0.3)
    axis.legend()
    st.pyplot(picture)
    plt.close(picture)