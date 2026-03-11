import instaloader
import browser_cookie3
import os

def create_session_from_browser(username):
    L = instaloader.Instaloader()
    try:
        print("Tentando extrair cookies do Chrome...")
        # browser_cookie3 tenta pegar cookies de todos os domínios
        # mas podemos especificar
        cj = browser_cookie3.chrome(domain_name='instagram.com')
        L.context._session.cookies = cj
        
        print("Testando login com cookies do Chrome...")
        username_logado = L.test_login()
        if username_logado:
            print(f"Sucesso! Logado como: {username_logado}")
            L.save_session_to_file(f"session_{username_logado}")
            print(f"Sessão salva para {username_logado}")
            return True
        else:
            print("Não foi possível validar o login com os cookies do navegador.")
            # Se o usuário não estiver logado no Chrome, isso falha.
    except Exception as e:
        print(f"Erro ao extrair cookies: {str(e)}")
    return False

if __name__ == "__main__":
    # O usuário mencionou SambaShop.BR, mas o script vai pegar o que estiver logado no Chrome.
    create_session_from_browser("SambaShop.BR")
