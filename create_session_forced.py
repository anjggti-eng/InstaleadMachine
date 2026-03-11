import instaloader
import os

def create_valid_session(username, cookies_dict):
    L = instaloader.Instaloader()
    # Injeta cookies
    for name, value in cookies_dict.items():
        L.context._session.cookies.set(name, value, domain='.instagram.com', path='/')
    
    # Define User-Agent
    L.context._session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36'
    })
    
    # Usa o próprio instaloader para salvar, para garantir o formato correto
    filename = f"session_{username}"
    try:
        # Nota: save_session_to_file no Instaloader as vezes exige que L.username esteja definido
        L.context.username = username
        L.save_session_to_file(filename)
        print(f"Sessão válida salva em {filename}")
    except Exception as e:
        print(f"Erro ao salvar via instaloader: {e}")
        # Se falhar, tentamos salvar manualmente no formato que o load_session espera
        # Instaloader carrega via pickle.load se o arquivo existir
        import pickle
        try:
            with open(filename, 'wb') as f:
                # O instaloader salva um dicionário ou o próprio CookieJar dependendo da versão
                # Na 4.15 ele salva o objeto 'context' as vezes? Não.
                # Vamos tentar salvar o CookieJar puramente mas sem metadados complexos
                pickle.dump(L.context._session.cookies, f)
            print(f"Sessão salva via pickle em {filename}")
        except Exception as e2:
            print(f"Erro no segundo fallback: {e2}")

if __name__ == "__main__":
    c = {
        "sessionid": "77500929460%3AYid0Ms9KMJa19J%3A1%3AAYg3MZ9J4cnrAcr-awh1N7tsoMb9QtkKw7VuofyXHg",
        "ds_user_id": "77500929460",
        "csrftoken": "EVOIVVCj6Bf1PSIMtPkRc6",
        "mid": "aa8PNQALAAHxQ6pWC3wujqKnIOtq",
        "ig_did": "FDBA896C-6661-4429-A4B9-7129883FBB45",
        "datr": "NQ-vaWbupPU_-w83pZ3KNqjA"
    }
    create_valid_session("SambaShop.BR", c)
