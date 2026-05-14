import pandas as pd
import ollama
import os

def get_data():
    url = "https://www.football-data.co.uk/mmz4281/2526/I1.csv"
    path = "serie_a_data.csv"
    
    try:
        df = pd.read_csv(url)
        df.to_csv(path, index=False)
        print("✅ Dati aggiornati dal server.")
        return df
    except:
        if os.path.exists(path):
            print("⚠️ Server offline. Caricamento dati locali...")
            return pd.read_csv(path)
        return None

def ai_analysis(query, data):
    # Prendi solo i dati essenziali per non saturare la memoria del modello
    context = data.tail(15)[['HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'FTR']].to_string()
    
    prompt = f"""
    Analizza i seguenti risultati recenti di Serie A:
    {context}
    
    Domanda: {query}
    Istruzioni: Rispondi in modo conciso. Se non trovi la risposta nei dati, dì che non hai abbastanza informazioni.
    """
    
    try:
        response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content']
    except Exception as e:
        return f"Errore: Assicurati che Ollama sia attivo! ({e})"

def main():
    df = get_data()
    if df is None:
        print("Errore critico: Nessun dato disponibile.")
        return

    print("\n--- SERIE A AI TERMINAL ---")
    while True:
        user_in = input("\nDomanda (o 'exit'): ")
        if user_in.lower() in ['exit', 'esci', 'quit']: break
        
        print("\nAnalizzando...")
        print(ai_analysis(user_in, df))

if __name__ == "__main__":
    main()