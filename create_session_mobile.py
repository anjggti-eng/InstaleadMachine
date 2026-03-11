import instaloader
import os

def checkpoint_handler(checkpoint_url):
    print(f"Checkpoint detectado: {checkpoint_url}")
    # Como não podemos interagir, vamos apenas avisar.
    return None

def create_session_checkpoint(username, password):
    L = instaloader.Instaloader()
    L.checkpoint_handler = checkpoint_handler
    
    # Tenta forçar um User-Agent bem comum
    L.context._session.headers.update({
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Mobile/15E148 Safari/604.1'
    })
    
    try:
        print(f"Tentando login para {username} (Modo Mobile)...")
        L.login(username, password)
        
        # Salva imediatamente após login
        filename = f"session_{username}"
        L.save_session_to_file(filename)
        print(f"Sessão salva em {filename}")

        if L.test_login():
            print(f"Sucesso! Validação test_login() confirmada.")
        else:
            print("Aviso: Login passou mas test_login falhou (sessão limitada mas salva).")
        return True
    except Exception as e:
        print(f"Erro: {str(e)}")
    return False

if __name__ == "__main__":
    create_session_checkpoint("SambaShop.BR", "samba123456789")
