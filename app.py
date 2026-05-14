import streamlit as st
import pandas as pd
import ollama
import plotly.express as px

# Configurazione Pagina
st.set_page_config(page_title="Serie A AI Analyst 2026", layout="wide", page_icon="⚽")

# --- FUNZIONI DI CARICAMENTO ---
@st.cache_data(ttl=3600)  # Aggiorna ogni ora
def load_live_data():
    url = "https://www.football-data.co.uk/mmz4281/2526/I1.csv"
    try:
        df = pd.read_csv(url)
        cols_map = {
            'Date': 'Data', 'HomeTeam': 'Casa', 'AwayTeam': 'Ospiti',
            'FTHG': 'GolC', 'FTAG': 'GolO', 'FTR': 'Risultato',
            'HS': 'TiriC', 'AS': 'TiriO', 'HST': 'PortaC', 'AST': 'PortaO'
        }
        df = df[list(cols_map.keys())].rename(columns=cols_map)
        df['Data'] = pd.to_datetime(df['Data'], dayfirst=True)
        return df
    except Exception as e:
        st.error(f"Errore nel recupero dati live: {e}")
        return pd.DataFrame()

# --- UI SIDEBAR ---
st.sidebar.title("⚙️ Pannello Controllo")
uploaded_file = st.sidebar.file_uploader("Carica Dataset Calciatori (CSV)", type="csv")

# --- LOGICA DATI ---
df_matches = load_live_data()

if uploaded_file:
    df_players = pd.read_csv(uploaded_file)
    st.sidebar.success("✅ Rosa caricata con successo!")
else:
    df_players = pd.DataFrame(columns=['Nome', 'Squadra', 'Ruolo', 'Gol'])
    st.sidebar.info("💡 Carica un CSV per analizzare i singoli giocatori.")

# --- MAIN INTERFACE ---
st.title("⚽ Serie A Intelligence - Capolavoro 2026")

if not df_matches.empty:
    squadre = sorted(df_matches['Casa'].unique())
    squadra_sel = st.selectbox("Seleziona una squadra per l'analisi:", squadre)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader(f"Statistiche Recenti: {squadra_sel}")
        # Ultime 5 partite della squadra
        recenti = df_matches[(df_matches['Casa'] == squadra_sel) | (df_matches['Ospiti'] == squadra_sel)].tail(5)
        st.dataframe(recenti, use_container_width=True)

    with col2:
        # Grafico Tiri (Visualizzazione per la commissione)
        fig = px.line(recenti, x='Data', y=['TiriC', 'TiriO'], title="Volume di Gioco (Tiri)")
        st.plotly_chart(fig, use_container_width=True)

    # --- AI CHAT ---
    st.divider()
    st.subheader("🤖 Chiedi all'Analista Tattico")
    domanda = st.chat_input("Esempio: Come sta andando la fase offensiva?")

    if domanda:
        with st.chat_message("user"):
            st.write(domanda)
        
        with st.chat_message("assistant"):
            # Prepariamo il contesto per l'IA
            context_matches = recenti.to_string()
            context_players = df_players[df_players['Squadra'] == squadra_sel].to_string() if not df_players.empty else "Dati rosa non disponibili."
            
            prompt = f"""
            Sei un esperto tattico della Serie A.
            Squadra analizzata: {squadra_sel}
            
            DATI ULTIME PARTITE:
            {context_matches}
            
            ROSA GIOCATORI:
            {context_players}
            
            RISPONDI ALLA DOMANDA: {domanda}
            Sii tecnico, usa i dati forniti e rispondi in Italiano professionale.
            """
            
            try:
                with st.spinner("Analisi tattica in corso..."):
                    res = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': prompt}])
                    st.write(res['message']['content'])
            except Exception as e:
                st.error(f"Errore connessione Ollama: {e}")