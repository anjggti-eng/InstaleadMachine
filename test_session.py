import instaloader
import os

def test_session():
    L = instaloader.Instaloader()
    username = "SambaShop.BR"
    session_filename = f"session_{username}"
    
    if not os.path.exists(session_filename):
        print(f"Erro: Arquivo {session_filename} não encontrado.")
        return

    try:
        L.load_session_from_file(username, filename=session_filename)
        
        # Injeta headers que o Instagram exige hoje em dia
        L.context._session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'X-IG-App-ID': '936619743392459',
            'X-ASBD-ID': '1294',
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': 'https://www.instagram.com/'
        })
        
        print(f"Sessão de {username} carregada com headers.")
        
        # Testa se está realmente logado
        username_logado = L.test_login()
        if username_logado:
            print(f"Sucesso! Logado como: {username_logado}")
        else:
            print("Erro: A sessão carregada não está válida.")
    except Exception as e:
        print(f"Erro ao testar sessão: {str(e)}")

if __name__ == "__main__":
    test_session()
