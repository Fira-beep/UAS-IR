import streamlit as st
import json
import os

DATA_PATH = "data/books.json"

# --- CONFIG HALAMAN ---
st.set_page_config(
    page_title="Book Explorer Hub",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- STYLING CSS KUSTOM (Fresh & Soft Pastel Theme) ---
st.markdown("""
<style>
    /* Latar Belakang Utama dengan Gradasi Soft Pink ke Fresh Mint */
    .stApp {
        background: linear-gradient(135deg, #FFF5F7 0%, #F0FDFA 100%);
    }

    /* Batasi lebar maksimal agar konten rapi di tengah */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1050px;
    }

    /* Judul Utama */
    h1 {
        color: #881337 !important; /* Soft Berry */
        font-weight: 800 !important;
    }

    /* Card/Container Putih Bersih dengan Shadow & Border Soft Rose */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border-radius: 16px !important;
        border: 1px solid #FCE7F3 !important;
        box-shadow: 0 4px 15px rgba(244, 114, 182, 0.06) !important;
        padding: 8px !important;
    }

    /* Badge Stok (Pastel Mint & Soft Rose) */
    .badge-in {
        background-color: #D1FAE5;
        color: #065F46;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }
    .badge-out {
        background-color: #FFE4E6;
        color: #9F1239;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }

    /* Teks Harga */
    .price-text {
        font-size: 1.35rem;
        font-weight: 800;
        color: #E11D48; /* Soft Coral Rose */
    }

    /* Bingkai Gambar Sampul */
    [data-testid="stImage"] img {
        border-radius: 12px;
        object-fit: contain;
        background-color: #FFFDFE;
        padding: 6px;
        border: 1px solid #FCE7F3;
    }

    /* Custom Tombol dengan Warna Rose Pink Gradient */
    div[data-testid="stLinkButton"] a {
        border-radius: 10px !important;
        font-weight: 600 !important;
        background: linear-gradient(135deg, #FB7185 0%, #F43F5E 100%) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 2px 8px rgba(244, 63, 94, 0.25) !important;
    }
    div[data-testid="stLinkButton"] a:hover {
        background: linear-gradient(135deg, #F43F5E 0%, #E11D48 100%) !important;
        box-shadow: 0 4px 12px rgba(244, 63, 94, 0.35) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
@st.cache_data
def load_data(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def format_rating(rating_val):
    rating_map = {
        "One": "⭐ 1/5", "Two": "⭐⭐ 2/5", "Three": "⭐⭐⭐ 3/5", 
        "Four": "⭐⭐⭐⭐ 4/5", "Five": "⭐⭐⭐⭐⭐ 5/5"
    }
    return rating_map.get(str(rating_val).title(), f"⭐ {rating_val}")

# --- LOAD DATA ---
data = load_data(DATA_PATH)

if data is None:
    st.error(f"❌ File data tidak ditemukan di path: `{DATA_PATH}`")
    st.info("Pastikan spider Scrapy telah dijalankan dan data tersimpan di folder `data/`.")
    st.stop()

# --- HEADER HERO & METRICS ---
st.title("🌸 Book Discovery Hub")
st.caption("Pusat pencarian dan eksplorasi data katalog buku interaktif.")

# Ringkasan Statistik
total_books = len(data)
in_stock_count = sum(1 for item in data if "in stock" in item.get("availability", "").lower())

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("Total Katalog", f"{total_books} Judul")
col_m2.metric("Stok Tersedia", f"{in_stock_count} Judul")
col_m3.metric("Status Server", "🟢 Aktif")

st.markdown("---")

# --- NAVIGASI TAB ---
tab_katalog, tab_tabel = st.tabs(["✨ Katalog List View", "📊 Tabel Data Lengkap"])

with tab_katalog:
    # --- CONTROL BAR ---
    st.markdown("##### 🔎 Cari & Filter Buku")
    f_col1, f_col2, f_col3 = st.columns([2.5, 1, 1.2])
    
    with f_col1:
        query = st.text_input("Cari Buku", placeholder="Ketik judul buku yang dicari...", label_visibility="collapsed")
    
    with f_col2:
        sort_option = st.selectbox(
            "Urutkan",
            ["Judul (A-Z)", "Judul (Z-A)"],
            label_visibility="collapsed"
        )
        
    with f_col3:
        availabilities = sorted(list(set([item.get("availability", "N/A") for item in data])))
        selected_avail = st.multiselect(
            "Filter Stok", 
            options=availabilities, 
            default=availabilities,
            label_visibility="collapsed"
        )

    # --- LOGIKA FILTER ---
    filtered = data
    if query:
        filtered = [item for item in filtered if item.get("title") and query.lower() in item["title"].lower()]
    if selected_avail:
        filtered = [item for item in filtered if item.get("availability", "N/A") in selected_avail]
    if sort_option == "Judul (A-Z)":
        filtered = sorted(filtered, key=lambda x: x.get("title", "").lower())
    elif sort_option == "Judul (Z-A)":
        filtered = sorted(filtered, key=lambda x: x.get("title", "").lower(), reverse=True)

    st.caption(f"Menampilkan **{len(filtered)}** dari {total_books} buku")
    st.markdown("<br>", unsafe_allow_html=True)

    # --- LIST LAYOUT ---
    if not filtered:
        st.info("🔍 Tidak ada buku yang cocok dengan kata kunci atau filter.")
    else:
        for item in filtered:
            title = item.get("title", "Tidak Ada Judul")
            link = item.get("link", "#")
            price = item.get("price", "N/A")
            rating = format_rating(item.get("rating", "N/A"))
            availability = item.get("availability", "N/A")
            image_url = item.get("image_url") or item.get("image") or item.get("img")
            
            # Kartu Baris Horizontal
            with st.container(border=True):
                c_img, c_info, c_action = st.columns([1.2, 4, 1.8], vertical_alignment="center")
                
                # Gambar Sampul
                with c_img:
                    if image_url:
                        st.image(image_url, width=100)
                    else:
                        st.markdown("📖 *No Cover*")
                
                # Detail Buku
                with c_info:
                    st.markdown(f"#### [{title}]({link})")
                    st.write(f"Rating: **{rating}**")
                    
                    is_in_stock = "in stock" in availability.lower()
                    badge_class = "badge-in" if is_in_stock else "badge-out"
                    st.markdown(f'<span class="{badge_class}">{availability}</span>', unsafe_allow_html=True)
                
                # Harga & Tombol
                with c_action:
                    st.markdown(f'<div class="price-text">{price}</div>', unsafe_allow_html=True)
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.link_button("🌐 Detail Buku", link, use_container_width=True)

with tab_tabel:
    st.markdown("##### 📊 Data Katalog")
    
    st.dataframe(
        filtered,
        column_config={
            "title": "Judul Buku",
            "price": "Harga",
            "rating": "Rating",
            "availability": "Ketersediaan",
            "link": st.column_config.LinkColumn("Tautan Detail"),
            "image_url": st.column_config.ImageColumn("Sampul")
        },
        use_container_width=True,
        hide_index=True
    )