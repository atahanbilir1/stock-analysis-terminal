import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.express as px
import statsmodels.api as sm
import urllib.request
import xml.etree.ElementTree as ET
import email.utils
from datetime import datetime, timedelta, timezone

st.set_page_config(page_title="Stock & ETF Analysis Terminal", layout="wide")

# --- DİL (LANGUAGE) AYARLARI ---
lang_choice = st.sidebar.radio("Language / Dil Seçimi", ["Türkçe", "English"])
lang = "TR" if lang_choice == "Türkçe" else "EN"

# Çeviri Sözlüğü
t = {
    "page_title": {"TR": "Hisse ve Fon Analiz Terminali", "EN": "Stock & ETF Analysis Terminal"},
    "nav_header": {"TR": "Navigasyon ve Filtreler", "EN": "Navigation & Filters"},
    "settings": {"TR": "Terminal Ayarları", "EN": "Terminal Settings"},
    "period": {"TR": "Analiz Periyodu", "EN": "Analysis Period"},
    "explorer": {"TR": "Piyasa Keşfi", "EN": "Market Explorer"},
    "manual_search": {"TR": "Manuel Arama", "EN": "Manual Search"},
    "sector_select": {"TR": "Sektör / Kategori Seçin", "EN": "Select Sector / Category"},
    "ticker_input": {"TR": "Hisse Kodu Yazın (Örn: AAPL):", "EN": "Enter Ticker Symbol (e.g., AAPL):"},
    "asset_select": {"TR": "Şirket / Fon Seçin", "EN": "Select Asset"},
    "info_text": {"TR": "Bu terminal, hisse senetleri ve fonlar üzerinde teknik görünümler, haber akışı ve zaman serisi tabanlı ekonometrik eğilimler sunmak üzere tasarlanmıştır.", "EN": "This terminal is designed to provide technical overviews, news flow, and time-series based econometric trends on stocks and ETFs."},
    "cur_price": {"TR": "Güncel Fiyat", "EN": "Current Price"},
    "period_high": {"TR": "Periyot İçi Zirve", "EN": "Period High"},
    "recent_dev": {"TR": "Son Gelişmeler", "EN": "Recent Developments"},
    "records": {"TR": "Kayıt", "EN": "Records"},
    "tab1": {"TR": "Teknik Görünüm", "EN": "Technical View"},
    "tab2": {"TR": "Trend ve Ekonometrik Model", "EN": "Trend & Econometric Model"},
    "tab3": {"TR": "Haber Akışı (Son 3 Ay)", "EN": "News Flow (Last 3 Months)"},
    "price_action": {"TR": "Fiyat Hareketi", "EN": "Price Action"},
    "date": {"TR": "Tarih", "EN": "Date"},
    "price": {"TR": "Fiyat (USD)", "EN": "Price (USD)"},
    "chart_note": {"TR": "Not: Grafiğin sağ üst köşesindeki araç çubuğundan çizgi simgesine tıklayarak grafik üzerine kendi destek/direnç çizgilerinizi çizebilirsiniz.", "EN": "Note: You can draw your own support/resistance lines on the chart by clicking the line icon on the top right toolbar."},
    "trend_dir": {"TR": "Trend Yönü", "EN": "Trend Direction"},
    "uptrend": {"TR": "Yükseliş Trendi: Model, zaman faktörünün fiyat üzerinde pozitif bir etkisi olduğunu göstermektedir.", "EN": "Uptrend: The model indicates that time has a positive effect on price."},
    "downtrend": {"TR": "Düşüş Trendi: Model, zaman faktörünün fiyat üzerinde negatif bir etkisi olduğunu göstermektedir.", "EN": "Downtrend: The model indicates that time has a negative effect on price."},
    "r2_title": {"TR": "Model Açıklayıcılığı (R-Kare)", "EN": "Model Explanatory Power (R-Squared)"},
    "var_ratio": {"TR": "Varyans Açıklama Oranı:", "EN": "Explained Variance Ratio:"},
    "eco_note_base": {"TR": "Ekonometristin Notu:", "EN": "Econometrician's Note:"},
    "eco_note_high": {"TR": "Düşük sapma oranları, mevcut trendin devamlılık ihtimalini teknik olarak desteklemektedir.", "EN": "Low deviation rates technically support the probability of trend continuation."},
    "eco_note_low": {"TR": "Modele yansımayan piyasa gürültüsü yüksek seviyededir; yapısal kırılmalara karşı dikkatli olunmalıdır.", "EN": "Market noise not reflected in the model is high; caution is advised regarding structural breaks."},
    "ols_summary": {"TR": "Ekonometrik Çıktı Tablosu (OLS Summary)", "EN": "Econometric Output Table (OLS Summary)"},
    "news_focus": {"TR": "Odaklı Finansal Gelişmeler", "EN": "Focused Financial Developments"},
    "publisher": {"TR": "Yayıncı: Yahoo Finance Ağı", "EN": "Publisher: Yahoo Finance Network"},
    "no_news": {"TR": "Son 3 aya ait finansal haber kaydı bulunamadı.", "EN": "No financial news records found for the last 3 months."},
    "no_flow": {"TR": "Bu varlık için güncel haber akışı sağlanamıyor.", "EN": "Current news flow cannot be provided for this asset."},
    "sys_error": {"TR": "Fiyat verisi çekilirken sistem hatası oluştu:", "EN": "System error occurred while fetching price data:"},
    "calc_error": {"TR": "Hesaplama modülünde bir hata oluştu:", "EN": "An error occurred in the calculation module:"},
    "no_data": {"TR": "Seçilen varlık için veri temin edilemedi. Lütfen parametreleri kontrol ediniz.", "EN": "Data could not be obtained for the selected asset. Please check your parameters."}
}

st.title(t["page_title"][lang])

# --- HABER ÇEKME FONKSİYONU ---
def haberleri_rss_ile_cek(sembol):
    url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={sembol}"
    haberler_listesi = []
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            xml_data = response.read()
        
        root = ET.fromstring(xml_data)
        tr_saati = timezone(timedelta(hours=3))
        
        for item in root.findall('./channel/item'):
            baslik = item.find('title').text
            link = item.find('link').text
            tarih_str = item.find('pubDate').text
            
            tarih_obj = email.utils.parsedate_to_datetime(tarih_str)
            tarih_obj = tarih_obj.astimezone(tr_saati)
            
            haberler_listesi.append({'title': baslik, 'link': link, 'date': tarih_obj})
    except Exception:
        pass 
    return haberler_listesi

# --- SOL KENAR ÇUBUĞU ---
st.sidebar.header(t["nav_header"][lang])
st.sidebar.subheader(t["settings"][lang])
zaman_araligi = st.sidebar.selectbox(t["period"][lang], ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)

st.sidebar.subheader(t["explorer"][lang])

# Kategori Sözlükleri
if lang == "TR":
    kategori_sozlugu = {
        "Büyük Teknoloji (FAANG+)": {"Apple": "AAPL", "Microsoft": "MSFT", "Amazon": "AMZN", "Alphabet (Google)": "GOOGL", "Meta": "META", "Netflix": "NFLX", "Tesla": "TSLA"},
        "Yapay Zeka ve Yarı İletken": {"Nvidia": "NVDA", "AMD": "AMD", "Intel": "INTC", "TSMC": "TSM", "Broadcom": "AVGO", "Qualcomm": "QCOM", "Micron": "MU", "ASML": "ASML", "Palantir": "PLTR", "Super Micro": "SMCI"},
        "Endeks Fonları (ETF)": {"S&P 500": "SPY", "Nasdaq 100": "QQQ", "Dow Jones": "DIA", "Russell 2000": "IWM", "Vanguard Total Market": "VTI"},
        "Biyoteknoloji ve İlaç": {"Moderna": "MRNA", "Pfizer": "PFE", "AbbVie": "ABBV", "Vertex": "VRTX", "Johnson & Johnson": "JNJ", "Eli Lilly": "LLY", "Merck": "MRK", "Amgen": "AMGN", "Gilead": "GILD"},
        "Savunma ve Havacılık": {"Lockheed Martin": "LMT", "Raytheon": "RTX", "Boeing": "BA", "General Dynamics": "GD", "Northrop Grumman": "NOC", "L3Harris": "LHX"},
        "Finans ve Bankacılık": {"JPMorgan": "JPM", "Bank of America": "BAC", "Goldman Sachs": "GS", "Morgan Stanley": "MS", "Visa": "V", "Mastercard": "MA", "PayPal": "PYPL"},
        "Enerji ve Emtia": {"ExxonMobil": "XOM", "Chevron": "CVX", "Shell": "SHEL", "BP": "BP", "NextEra": "NEE", "Altın Fonu": "GLD", "Gümüş Fonu": "SLV"}
    }
else:
    kategori_sozlugu = {
        "Big Tech (FAANG+)": {"Apple": "AAPL", "Microsoft": "MSFT", "Amazon": "AMZN", "Alphabet (Google)": "GOOGL", "Meta": "META", "Netflix": "NFLX", "Tesla": "TSLA"},
        "AI & Semiconductors": {"Nvidia": "NVDA", "AMD": "AMD", "Intel": "INTC", "TSMC": "TSM", "Broadcom": "AVGO", "Qualcomm": "QCOM", "Micron": "MU", "ASML": "ASML", "Palantir": "PLTR", "Super Micro": "SMCI"},
        "Index Funds (ETF)": {"S&P 500": "SPY", "Nasdaq 100": "QQQ", "Dow Jones": "DIA", "Russell 2000": "IWM", "Vanguard Total Market": "VTI"},
        "Biotech & Pharma": {"Moderna": "MRNA", "Pfizer": "PFE", "AbbVie": "ABBV", "Vertex": "VRTX", "Johnson & Johnson": "JNJ", "Eli Lilly": "LLY", "Merck": "MRK", "Amgen": "AMGN", "Gilead": "GILD"},
        "Defense & Aerospace": {"Lockheed Martin": "LMT", "Raytheon": "RTX", "Boeing": "BA", "General Dynamics": "GD", "Northrop Grumman": "NOC", "L3Harris": "LHX"},
        "Finance & Banking": {"JPMorgan": "JPM", "Bank of America": "BAC", "Goldman Sachs": "GS", "Morgan Stanley": "MS", "Visa": "V", "Mastercard": "MA", "PayPal": "PYPL"},
        "Energy & Commodities": {"ExxonMobil": "XOM", "Chevron": "CVX", "Shell": "SHEL", "BP": "BP", "NextEra": "NEE", "Gold ETF": "GLD", "Silver ETF": "SLV"}
    }

kategori = st.sidebar.selectbox(t["sector_select"][lang], list(kategori_sozlugu.keys()) + [t["manual_search"][lang]])

if kategori == t["manual_search"][lang]:
    hisse_sembol = st.sidebar.text_input(t["ticker_input"][lang], "AAPL").upper()
else:
    secilen_ad = st.sidebar.selectbox(t["asset_select"][lang], list(kategori_sozlugu[kategori].keys()))
    hisse_sembol = kategori_sozlugu[kategori][secilen_ad]

st.sidebar.markdown("---")
st.sidebar.info(t["info_text"][lang])

# --- VERİ ÇEKME VE İŞLEME ---
try:
    hisse_nesnesi = yf.Ticker(hisse_sembol)
    veri = hisse_nesnesi.history(period=zaman_araligi)
except Exception as e:
    st.error(f"{t['sys_error'][lang]} {e}")
    veri = pd.DataFrame()

if not veri.empty and len(veri) > 1:
    try:
        kapanislar = veri['Close'].values
        guncel_fiyat = float(kapanislar[-1])
        dunku_fiyat = float(kapanislar[-2])
        degisim = ((guncel_fiyat - dunku_fiyat) / dunku_fiyat) * 100
        
        guncel_haberler = haberleri_rss_ile_cek(hisse_sembol)
        
        c1, c2, c3 = st.columns(3)
        c1.metric(f"{hisse_sembol} {t['cur_price'][lang]}", f"{guncel_fiyat:.2f} USD", f"{degisim:.2f}%")
        c2.metric(t["period_high"][lang], f"{float(veri['High'].max()):.2f} USD")
        c3.metric(t["recent_dev"][lang], f"{len(guncel_haberler)} {t['records'][lang]}")
        
        tab1, tab2, tab3 = st.tabs([t["tab1"][lang], t["tab2"][lang], t["tab3"][lang]])
        
        with tab1:
            veri_grafik = veri.copy().reset_index()
            fig = px.line(veri_grafik, x='Date', y='Close', title=f"{hisse_sembol} {t['price_action'][lang]}")
            
            fig.update_layout(
                dragmode='drawline',
                newshape=dict(line_color='cyan', line_width=2),
                xaxis_title=t["date"][lang],
                yaxis_title=t["price"][lang]
            )
            
            st.plotly_chart(fig, use_container_width=True, config={
                'modeBarButtonsToAdd': ['drawline', 'drawopenpath', 'eraseshape'],
                'displayModeBar': True
            })
            st.caption(t["chart_note"][lang])
            
        with tab2:
            X_degerleri = np.arange(len(veri))
            X = sm.add_constant(X_degerleri)
            y = kapanislar
            
            model = sm.OLS(y, X).fit()
            
            r_kare = float(model.rsquared)
            egim = float(model.params[1])
            
            col_left, col_right = st.columns(2)
            
            with col_left:
                st.write(f"### {t['trend_dir'][lang]}")
                if egim > 0:
                    st.success(t["uptrend"][lang])
                else:
                    st.warning(t["downtrend"][lang])
                    
            with col_right:
                st.write(f"### {t['r2_title'][lang]}")
                guvenlik_orani = min(max(r_kare, 0.0), 1.0)
                st.progress(guvenlik_orani)
                st.write(f"{t['var_ratio'][lang]} %{r_kare*100:.1f}")
                
            istatistik_sonuc = t["eco_note_high"][lang] if r_kare > 0.7 else t["eco_note_low"][lang]
            st.info(f"{t['eco_note_base'][lang]} {hisse_sembol} - %{r_kare*100:.1f}. {istatistik_sonuc}")
            
            with st.expander(t["ols_summary"][lang]):
                st.text(model.summary())
                
        with tab3:
            st.subheader(f"{hisse_sembol} {t['news_focus'][lang]}")
            
            if guncel_haberler:
                tr_saati = timezone(timedelta(hours=3))
                su_an = datetime.now(tr_saati)
                uc_ay_once = su_an - timedelta(days=90)
                
                haber_bulundu = False
                for h in guncel_haberler:
                    haber_tarihi = h['date']
                    
                    if haber_tarihi >= uc_ay_once:
                        haber_bulundu = True
                        tarih_str = haber_tarihi.strftime('%Y-%m-%d %H:%M')
                        baslik = h['title']
                        link = h['link']
                        
                        st.markdown(f"- **{tarih_str}** | {t['publisher'][lang]} | [{baslik}]({link})")
                
                if not haber_bulundu:
                    st.info(t["no_news"][lang])
            else:
                st.info(t["no_flow"][lang])
                
    except Exception as e:
        st.error(f"{t['calc_error'][lang]} {e}")
else:
    st.warning(t["no_data"][lang])