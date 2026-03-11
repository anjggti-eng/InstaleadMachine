import instaloader
import sys
import os

def create_session(username, password):
    L = instaloader.Instaloader()
    # Define um User-Agent comum de navegador para evitar bloqueio
    L.context._session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
    })
    try:
        print(f"Tentando login para {username}...")
        L.login(username, password)
        
        # Verifica se realmente logou
        if L.test_login():
            # Salva a sessão no arquivo que o app.py espera
            session_filename = f"session_{username}"
            L.save_session_to_file(session_filename)
            print(f"Sucesso! Sessão salva em {session_filename}")
            return True
        else:
            print("Erro: Login parece ter tido êxito mas test_login() falhou. Verificando checkpoints...")
            return False
    except instaloader.exceptions.TwoFactorAuthRequiredException:
        print("Erro: Autenticação de dois fatores (2FA) é necessária.")
        # Se precisar de 2FA, o script precisaria ser interativo, mas vamos tentar o simples primeiro.
    except Exception as e:
        print(f"Erro ao criar sessão: {str(e)}")
    return False

if __name__ == "__main__":
    user = "SambaShop.BR"
    pasw = "samba123456789"
    create_session(user, pasw)
