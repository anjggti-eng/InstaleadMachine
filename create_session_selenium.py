import time
import os
import instaloader
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def create_session_via_selenium(username, password):
    L = instaloader.Instaloader()
    
    options = Options()
    # options.add_argument("--headless") # Opcional: tirar o comentário para rodar sem abrir janela
    
    print("Iniciando Chrome...")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        print("Acessando Instagram...")
        driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(3)
        
        # Preenche login
        print(f"Preenchendo credenciais para {username}...")
        user_input = driver.find_element("name", "username")
        pass_input = driver.find_element("name", "password")
        
        user_input.send_keys(username)
        pass_input.send_keys(password)
        
        # Clica em entrar
        login_btn = driver.find_element("xpath", "//button[@type='submit']")
        login_btn.click()
        
        print("Aguardando login (30 segundos)...")
        # Espera até logar ou timeout
        logged_in = False
        for _ in range(30):
            time.sleep(1)
            if "sessionid" in [c['name'] for c in driver.get_cookies()]:
                logged_in = True
                break
        
        if not logged_in:
            print("Erro: Login não detectado. Verifique se há checkpoint/2FA na tela do Chrome.")
            time.sleep(10) # Tempo para o usuário ver se houve erro
            return False

        print("Login detectado! Extraindo cookies...")
        
        # Sincroniza User-Agent
        user_agent = driver.execute_script("return navigator.userAgent")
        L.context._session.headers.update({'User-Agent': user_agent})
        
        # Transfere cookies para o Instaloader
        for c in driver.get_cookies():
            L.context._session.cookies.set(c['name'], c['value'], domain=c['domain'], path=c['path'])
        
        # Sincroniza CSRF
        csrf = L.context._session.cookies.get('csrftoken', domain='.instagram.com')
        if csrf:
            L.context._session.headers.update({'X-CSRFToken': csrf})
            
        print("Validando sessão com Instaloader...")
        username_logado = L.test_login()
        if not username_logado:
            # Tenta pegar do cookie ds_user_id se test_login falhar mas tivermos cookies
            for c in driver.get_cookies():
                if c['name'] == 'ds_user_id':
                    username_logado = username
                    break
        
        if username_logado:
            session_filename = f"session_{username_logado}"
            L.save_session_to_file(session_filename)
            print(f"Sucesso! Sessão salva em {session_filename}")
            return True
        else:
            print("Erro ao validar sessão após login.")
            
    except Exception as e:
        print(f"Erro no processo: {str(e)}")
    finally:
        driver.quit()
    return False

if __name__ == "__main__":
    create_session_via_selenium("SambaShop.BR", "samba123456789")
