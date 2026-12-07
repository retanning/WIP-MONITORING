import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import html
import os
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="DASHBOARD WIP RETANNING", layout="wide")

# --- HEADER COVER BANNER & JUDUL DI BAWAHNYA ---
img_path = "Animasi 3D Retanning.png"
if os.path.exists(img_path):
    with open(img_path, "rb") as f:
        img_base64 = base64.b64encode(f.read()).decode("utf-8")
    st.markdown(
        f"""
        <div style="width: 100%; margin-bottom: 14px;">
            <img src="data:image/png;base64,{img_base64}"
                 style="width: 100%; height: 250px; object-fit: cover; object-position: center 20%;
                        border-radius: 12px; border: 2px solid #4E8D9C;
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);" />
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    st.warning(f"File '{img_path}' tidak ditemukan di repository.")

st.markdown(
    "<h1 style='margin: 0 0 6px 0; padding: 0; letter-spacing: 0.6px;'>DASHBOARD WIP RETANNING</h1>",
    unsafe_allow_html=True
)

st.divider()

# --- KONEKSI LANGSUNG KE GOOGLE SHEETS (AMBIL SEMUA BARIS) ---
SHEET_ID = "1vdi-eF27WHpqUUTIJOvShgQAEPssuAG87pCaOnnQ31Y"
GID = "0"
url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

DRUM_ORDER = [
    "Drum 1", "Drum 2", "Drum 3", "Drum 4", "Drum 5", "Drum 6",
    "Drum 7", "Drum 8", "Drum 9", "Drum 10", "Drum 11",
    "Drum 1 B", "Drum 2 B", "Drum 3 B", "Drum 4 B", "Drum 5 B",
    "Drum 6 B", "Drum 7 B", "Drum 8 B", "Drum 9 B",
    "Huni 1", "Huni 2", "Huni 3", "Huni 4", "Huni 5"
]

HARI_INDO = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu"
}

BULAN_INDO = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}

def format_tgl_indo(dt, multiline=False):
    hari = HARI_INDO[dt.weekday()]
    tgl = f"{dt.day} {BULAN_INDO[dt.month]} {dt.year}"
    if multiline:
        return f"<span style='font-size:11px; color:#93c5fd;'>{hari}</span><br>{tgl}"
    return f"{hari}, {tgl}"

PALETTE_PO = [
    ("#DBEAFE", "#1E3A8A"), ("#FEF3C7", "#78350F"), ("#DCFCE7", "#14532D"),
    ("#FCE7F3", "#831843"), ("#E0E7FF", "#312E81"), ("#FFEDD5", "#7C2D12"),
    ("#CCFBF1", "#134E4A"), ("#F3E8FF", "#581C87"), ("#FEE2E2", "#7F1D1D"),
    ("#ECFCCB", "#365314"), ("#CFFAFE", "#164E63"), ("#FAE8FF", "#701A75"),
    ("#FEF9C3", "#713F12"), ("#E2E8F0", "#0F172A"), ("#D1FAE5", "#064E3B"),
    ("#FFE4E6", "#881337")
]

def parse_indo_number(val):
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s or s.lower() in ['nan', 'none', '-']:
        return 0.0
    if ',' in s and '.' in s:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    elif '.' in s:
        parts = s.split('.')
        if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
            s = s.replace('.', '')
    elif ',' in s:
        s = s.replace(',', '.')
    s = re.sub(r'[^\d.-]', '', s)
    try:
        return float(s) if s else 0.0
    except ValueError:
        return 0.0

def parse_indo_date(series, default_year=2026):
    bulan_map = {
        r'\bMei\b': 'May', r'\bAgu\b': 'Aug', r'\bAgs\b': 'Aug',
        r'\bOkt\b': 'Oct', r'\bDes\b': 'Dec', r'\bJan\b': 'Jan',
        r'\bFeb\b': 'Feb', r'\bMar\b': 'Mar', r'\bApr\b': 'Apr',
        r'\bJun\b': 'Jun', r'\bJul\b': 'Jul', r'\bSep\b': 'Sep'
    }

    def convert_one(raw_val):
        if pd.isna(raw_val):
            return pd.NaT
        val = str(raw_val).strip()
        if not val or val.lower() in ['nan', 'none', 'nat', '<na>', '-']:
            return pd.NaT

        for indo, eng in bulan_map.items():
            val = re.sub(indo, eng, val, flags=re.IGNORECASE)

        val = re.sub(r'^00\d{2}-', f'{default_year}-', val)
        val = re.sub(r'([/-])00\d{2}$', rf'\g<1>{default_year}', val)

        if re.match(r'^\d{4}-\d{1,2}-\d{1,2}', val):
            return pd.to_datetime(val[:10], format='%Y-%m-%d', errors='coerce')

        if not re.search(r'\b\d{2,4}$', val):
            val = f"{val}-{default_year}"

        return pd.to_datetime(val, dayfirst=True, errors='coerce')

    return series.apply(convert_one)

@st.cache_data(ttl=60)
def load_data():
    df = pd.read_csv(url, dtype=str)
    
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
        
    df.columns = df.columns.str.strip()
    
    # Ambil Kolom AE (index ke-30) secara langsung untuk jadwal Drum Retanning
    if df.shape[1] > 30:
        df['Drum_AE'] = df.iloc[:, 30].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        df.loc[df['Drum_AE'].isin(['nan', 'None', '<NA>', '']), 'Drum_AE'] = pd.NA
    else:
        df['Drum_AE'] = pd.NA
    
    # Hapus baris total/filter di baris ke-2 (yang kolom WIP & Article-nya kosong)
    df = df[df['WIP'].notna() | df['Article'].notna()].copy()
    
    # Bersihkan spasi berlebih pada kolom teks agar filter rapi
    text_cols = ['PO', 'Warna', 'Origin', 'Grade', 'Article', 'Status Planning', 'Posisi', 'WIP', 'Status Produksi']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
            df.loc[df[col].isin(['nan', 'None', '<NA>', '']), col] = pd.NA
    
    # Bersihkan tipe data angka
    for col in ['Lembar', 'Sqft', 'LD Stock']:
        if col in df.columns:
            df[col] = df[col].apply(parse_indo_number)
            
    # Bersihkan tipe data tanggal proses
    date_cols = [
        'Tanggal Retanning', 'Tanggal Bongkar Retanning',
        'Tanggal Pilling Retanning', 'Tanggal Hanging', 'Tanggal Bongkar Hanging'
    ]
    for col in date_cols:
        if col in df.columns:
            df[col] = parse_indo_date(df[col])
            
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal membaca data dari Google Sheets: {e}")
    st.stop()

if df is None or df.empty:
    st.warning("⚠️ Data belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
    st.stop()

# ==========================================
# FILTER INTERAKTIF (KOSONG = TAMPIL SEMUA)
# ==========================================
st.sidebar.header("🔍 Filter Data")
st.sidebar.caption("Klik atau ketik untuk mencari. Biarkan kosong untuk menampilkan semua data.")

po_list = sorted(df['PO'].dropna().unique())
sel_po = st.sidebar.multiselect("Cari / Pilih Nomor PO", options=po_list, default=[], placeholder="Ketik atau pilih Nomor PO...")

wip_list = sorted(df['WIP'].dropna().unique())
sel_wip = st.sidebar.multiselect("Status WIP", options=wip_list, default=[], placeholder="Pilih Status WIP...")

art_list = sorted(df['Article'].dropna().unique())
sel_art = st.sidebar.multiselect("Article", options=art_list, default=[], placeholder="Pilih Article...")

warna_list = sorted(df['Warna'].dropna().unique())
sel_warna = st.sidebar.multiselect("Warna", options=warna_list, default=[], placeholder="Ketik atau pilih Warna...")

origin_list = sorted(df['Origin'].dropna().unique())
sel_origin = st.sidebar.multiselect("Origin", options=origin_list, default=[], placeholder="Pilih Origin...")

grade_list = sorted(df['Grade'].dropna().unique())
sel_grade = st.sidebar.multiselect("Grade", options=grade_list, default=[], placeholder="Pilih Grade...")

plan_list = sorted(df['Status Planning'].dropna().unique())
sel_plan = st.sidebar.multiselect("Status Planning", options=plan_list, default=[], placeholder="Pilih Status Planning...")

df_filtered = df.copy()
if sel_po:
    df_filtered = df_filtered[df_filtered['PO'].isin(sel_po)]
if sel_wip:
    df_filtered = df_filtered[df_filtered['WIP'].isin(sel_wip)]
if sel_art:
    df_filtered = df_filtered[df_filtered['Article'].isin(sel_art)]
if sel_warna:
    df_filtered = df_filtered[df_filtered['Warna'].isin(sel_warna)]
if sel_origin:
    df_filtered = df_filtered[df_filtered['Origin'].isin(sel_origin)]
if sel_grade:
    df_filtered = df_filtered[df_filtered['Grade'].isin(sel_grade)]
if sel_plan:
    df_filtered = df_filtered[df_filtered['Status Planning'].isin(sel_plan)]

# ==========================================
# 1. DATA WIP (PALET #4E8D9C & #85C79A + BORDER)
# ==========================================
st.subheader("📌 Data WIP")

def render_kpi_card(label, value, border_hex, bg_rgba, accent_hex):
    return f"""
    <div style="
        border: 2px solid {border_hex};
        border-left: 7px solid {border_hex};
        background-color: {bg_rgba};
        border-radius: 10px;
        padding: 16px 18px;
        margin-bottom: 8px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    ">
        <div style="
            font-size: 13px;
            font-weight: 600;
            color: {accent_hex};
            letter-spacing: 0.3px;
            margin-bottom: 6px;
            text-transform: uppercase;
        ">{label}</div>
        <div style="
            font-size: 28px;
            font-weight: 700;
            line-height: 1.2;
        ">{value}</div>
    </div>
    """

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(
        render_kpi_card(
            "Total Lot / PO",
            f"{len(df_filtered):,}",
            border_hex="#4E8D9C",
            bg_rgba="rgba(78, 141, 156, 0.14)",
            accent_hex="#4E8D9C"
        ),
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        render_kpi_card(
            "Total Lembar",
            f"{df_filtered['Lembar'].sum():,.0f}",
            border_hex="#85C79A",
            bg_rgba="rgba(133, 199, 154, 0.14)",
            accent_hex="#85C79A"
        ),
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        render_kpi_card(
            "Total Sqft",
            f"{df_filtered['Sqft'].sum():,.0f}",
            border_hex="#4E8D9C",
            bg_rgba="rgba(78, 141, 156, 0.14)",
            accent_hex="#4E8D9C"
        ),
        unsafe_allow_html=True
    )

with c4:
    ld_val = f"{df_filtered['LD Stock'].mean():.1f} Hari" if not df_filtered.empty else "0.0 Hari"
    st.markdown(
        render_kpi_card(
            "Rata-rata LD Stock",
            ld_val,
            border_hex="#85C79A",
            bg_rgba="rgba(133, 199, 154, 0.14)",
            accent_hex="#85C79A"
        ),
        unsafe_allow_html=True
    )

st.divider()

# ==========================================
# 2. MONITORING STATUS PRODUKSI & WIP
# ==========================================
st.subheader("🏭 Monitoring Status Produksi & WIP")

df_wip_retanning = df_filtered[
    (df_filtered['Posisi'].fillna('').astype(str).str.upper() == 'RETANNING') &
    (df_filtered['WIP'].fillna('').astype(str).str.upper() != 'SELESAI') &
    (df_filtered['WIP'].notna())
].copy()

col_kiri, col_kanan = st.columns(2)

with col_kiri:
    st.markdown("**Jumlah Lot / PO Aktif di Posisi RETANNING (Tanpa 'Selesai')**")
    wip_summary = df_wip_retanning.groupby('WIP', as_index=False).agg(
        Jumlah_PO=('PO', 'count'),
        Total_Sqft=('Sqft', 'sum')
    ).sort_values('Jumlah_PO', ascending=False)
    
    if not wip_summary.empty:
        fig_wip = px.bar(
            wip_summary, x='WIP', y='Jumlah_PO', color='WIP',
            text='Jumlah_PO',
            height=420
        )
        fig_wip.update_traces(textposition='outside')
        fig_wip.update_layout(margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
        st.plotly_chart(fig_wip, use_container_width=True)
    else:
        st.info("Tidak ada lot aktif di posisi RETANNING pada filter yang dipilih.")

with col_kanan:
    st.markdown(f"**Daftar Lot Produksi Aktif ({len(df_wip_retanning):,} Lot)**")
    if not df_wip_retanning.empty:
        kolom_tampil = ['PO', 'WIP', 'Article', 'Warna', 'Grade', 'Lembar', 'Sqft', 'LD Stock']
        kolom_ada = [c for c in kolom_tampil if c in df_wip_retanning.columns]
        
        df_tabel_aktif = df_wip_retanning[kolom_ada].sort_values(['WIP', 'PO'])
        st.dataframe(
            df_tabel_aktif,
            use_container_width=True,
            height=420,
            hide_index=True,
            column_config={
                "Lembar": st.column_config.NumberColumn("Lembar", format="%,.0f"),
                "Sqft": st.column_config.NumberColumn("Sqft", format="%,.2f"),
                "LD Stock": st.column_config.NumberColumn("LD Stock (Hari)", format="%.0f"),
            }
        )
    else:
        st.info("Tidak ada daftar lot aktif pada filter yang dipilih.")

st.divider()

# ==========================================
# 3. TIMELINE JADWAL DRUM RETANNING (GANTT MATRIX)
# ==========================================
st.subheader("📅 Timeline Proses Produksi Retanning per Drum")
st.caption("Jadwal penggunaan Drum berdasarkan Tanggal Retanning hingga Tanggal Bongkar Retanning (warna blok berubah mengikuti pergantian Nomor PO).")

df_drum_src = df_filtered[
    df_filtered['Drum_AE'].isin(DRUM_ORDER) &
    df_filtered['Tanggal Retanning'].notna()
].copy()

if not df_drum_src.empty:
    df_drum_src['_orig_idx'] = range(len(df_drum_src))
    df_drum_src = df_drum_src.sort_values(['Tanggal Retanning', '_orig_idx'], ascending=[True, True])

    po_color_map = {}
    for po_val in df_drum_src['PO'].fillna('-').astype(str):
        if po_val not in po_color_map:
            po_color_map[po_val] = PALETTE_PO[len(po_color_map) % len(PALETTE_PO)]

    schedule = {}
    all_dates = []

    for _, row in df_drum_src.iterrows():
        drum = row['Drum_AE']
        start_dt = row['Tanggal Retanning'].normalize()
        end_dt = row['Tanggal Bongkar Retanning'].normalize() if pd.notna(row['Tanggal Bongkar Retanning']) else start_dt
        if end_dt < start_dt:
            end_dt = start_dt

        warna_str = str(row['Warna']) if pd.notna(row['Warna']) else "-"
        po_str = str(row['PO']) if pd.notna(row['PO']) else "-"
        label = f"{warna_str} ({po_str})"

        for d in pd.date_range(start_dt, end_dt, freq='D'):
            all_dates.append(d)
            key = (drum, d)
            if key not in schedule:
                schedule[key] = (start_dt, [(label, po_str)])
            else:
                prev_start, prev_items = schedule[key]
                if start_dt > prev_start:
                    schedule[key] = (start_dt, [(label, po_str)])
                elif start_dt == prev_start:
                    if (label, po_str) not in prev_items:
                        prev_items.append((label, po_str))

    min_date = min(all_dates).date()
    max_date = max(all_dates).date()

    if min_date == max_date:
        tgl_mulai = min_date
        tgl_selesai = max_date
        st.info(f"Menampilkan jadwal untuk tanggal: **{format_tgl_indo(pd.to_datetime(min_date))}**")
    else:
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            tgl_mulai = st.date_input("Dari Tanggal:", value=min_date, min_value=min_date, max_value=max_date)
        with col_d2:
            tgl_selesai = st.date_input("Sampai Tanggal:", value=max_date, min_value=min_date, max_value=max_date)

    if not tgl_mulai or not tgl_selesai:
        st.warning("Silakan pilih tanggal mulai dan tanggal selesai.")
    elif tgl_mulai > tgl_selesai:
        st.warning("Tanggal mulai tidak boleh lebih besar dari tanggal selesai.")
    else:
        date_cols = pd.date_range(pd.to_datetime(tgl_mulai), pd.to_datetime(tgl_selesai), freq='D')

        css = """
        <style>
        .gantt-wrapper {
            width: 100%;
            overflow-x: auto;
            max-height: 760px;
            overflow-y: auto;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            background: #ffffff;
        }
        .gantt-table {
            border-collapse: separate;
            border-spacing: 0;
            width: max-content;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-size: 12px;
        }
        .gantt-table th, .gantt-table td {
            border-right: 1px solid #cbd5e1;
            border-bottom: 1px solid #cbd5e1;
            padding: 8px 10px;
            text-align: center;
            vertical-align: middle;
        }
        .gantt-table thead th {
            position: sticky;
            top: 0;
            background: #1e293b;
            color: #ffffff;
            font-weight: 600;
            z-index: 2;
            min-width: 155px;
            white-space: nowrap;
            line-height: 1.3;
        }
        .gantt-table thead th.sticky-col {
            left: 0;
            z-index: 4;
            min-width: 105px;
            background: #0f172a;
        }
        .gantt-table tbody td.sticky-col {
            position: sticky;
            left: 0;
            background: #f8fafc;
            color: #0f172a;
            font-weight: 700;
            text-align: left;
            z-index: 3;
            min-width: 105px;
            border-right: 2px solid #94a3b8;
        }
        .gantt-cell-filled {
            font-weight: 600;
            line-height: 1.35;
            min-width: 155px;
            max-width: 185px;
            word-wrap: break-word;
        }
        .gantt-cell-empty {
            background: #ffffff;
            color: #cbd5e1;
            min-width: 155px;
        }
        </style>
        """

        header_cells = '<th class="sticky-col">Drum</th>'
        for d in date_cols:
            header_cells += f"<th>{format_tgl_indo(d, multiline=True)}</th>"

        body_rows = ""
        for drum in DRUM_ORDER:
            row_html = f'<tr><td class="sticky-col">{html.escape(drum)}</td>'
            for d in date_cols:
                entry = schedule.get((drum, d))
                if entry:
                    _, items = entry
                    bg_color, txt_color = po_color_map.get(items[-1][1], ("#DBEAFE", "#1E3A8A"))
                    cell_text = " / ".join(html.escape(lbl) for lbl, _ in items)
                    tooltip = f"{drum} | {format_tgl_indo(d)} | {cell_text}"
                    row_html += (
                        f'<td class="gantt-cell-filled" title="{tooltip}" '
                        f'style="background-color:{bg_color}; color:{txt_color};">{cell_text}</td>'
                    )
                else:
                    row_html += '<td class="gantt-cell-empty">-</td>'
            row_html += "</tr>"
            body_rows += row_html

        full_html = f'{css}<div class="gantt-wrapper"><table class="gantt-table"><thead><tr>{header_cells}</tr></thead><tbody>{body_rows}</tbody></table></div>'
        st.markdown(full_html, unsafe_allow_html=True)
else:
    st.info("Tidak ada data jadwal Drum Retanning pada filter yang dipilih.")

st.divider()

# Tabel Detail Data
with st.expander("📋 Lihat Tabel Detail Data WIP"):
    st.dataframe(df_filtered, use_container_width=True)
