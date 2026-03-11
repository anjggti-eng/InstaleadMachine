import time
import random
import re
import pandas as pd
import customtkinter as ctk
import instaloader
import threading
import sys
import os
import browser_cookie3
import webbrowser
import requests
import logging
from collections import deque

VERSION = "3.0.1_DEFINITIVE"

try:
    import selenium
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# ConfiguraÃ§Ã£o de Logs
logging.basicConfig(
    filename="captura_erro.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

if sys.stdout is None: sys.stdout = open(os.devnull, 'w')
if sys.stderr is None: sys.stderr = open(os.devnull, 'w')

logging.info(f"Aplicativo {VERSION} Iniciado")

L = instaloader.Instaloader()
dados = []
stop_event = threading.Event()
SAFE_DELAY_MIN = 1.5
SAFE_DELAY_MAX = 3.0
BATCH_PAUSE_EVERY = 25
BATCH_PAUSE_SECONDS = 120
REQUESTS_PER_MINUTE = 15
REQUEST_WINDOW_SECONDS = 60
COOLDOWN_MINUTES = 45
COOLDOWN_FILE = "rate_limit_lock.txt"
_request_timestamps = deque()

def extrair_contatos(texto):
    if not texto: return "", ""
    email_match = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", texto)
    tel_match = re.findall(r"\+?\d{10,13}", texto)
    email = email_match[0] if email_match else ""
    telefone = tel_match[0] if tel_match else ""
    return email, telefone

def atualizar_status(msg, cor="white"):
    app.after(0, lambda: status.configure(text=msg, text_color=cor))

def _cooldown_until():
    if not os.path.exists(COOLDOWN_FILE):
        return None
    try:
        with open(COOLDOWN_FILE, "r") as f:
            return float(f.read().strip())
    except Exception:
        return None

def _set_cooldown(minutes):
    until = time.time() + (minutes * 60)
    try:
        with open(COOLDOWN_FILE, "w") as f:
            f.write(str(until))
    except Exception:
        pass
    return until

def _check_cooldown():
    until = _cooldown_until()
    if until and until > time.time():
        resume_at = time.strftime("%H:%M", time.localtime(until))
        remaining_min = int((until - time.time()) / 60)
        atualizar_status(f"Cooldown ativo. Tente apos {resume_at} (~{remaining_min} min).", "red")
        return True
    if until:
        try:
            os.remove(COOLDOWN_FILE)
        except Exception:
            pass
    return False

def _rate_limit_guard():
    now = time.time()
    while _request_timestamps and now - _request_timestamps[0] > REQUEST_WINDOW_SECONDS:
        _request_timestamps.popleft()
    if len(_request_timestamps) >= REQUESTS_PER_MINUTE:
        wait = (REQUEST_WINDOW_SECONDS - (now - _request_timestamps[0])) + random.uniform(3, 7)
        wait = max(1, wait)
        atualizar_status(f"Pausa anti-bloqueio ({int(wait)}s)...")
        time.sleep(wait)
    _request_timestamps.append(time.time())

def normalizar_usuario_instagram(entrada):
    if not entrada:
        return ""

    texto = entrada.strip()
    texto = re.sub(r"^https?://(www\.)?instagram\.com/", "", texto, flags=re.IGNORECASE)
    texto = texto.split("?")[0].split("#")[0].strip("/")
    texto = texto.replace("@", "").strip()
    if "/" in texto:
        texto = texto.split("/")[0]
    return texto

def injetar_headers_seguranca(user_agent=None):
    """Injeta os headers que o Instagram exige para sessÃµes de navegador."""
    # Se nÃ£o passarem UA, tenta ler o salvo ou usa o padrÃ£o estÃ¡vel do Chrome
    if not user_agent:
        if os.path.exists("session_metadata.txt"):
            with open("session_metadata.txt", "r") as f:
                user_agent = f.read().strip()
    
    ua = user_agent if user_agent else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36'
    
    # Salva o UA para persistÃªncia entre reinicializaÃ§Ãµes
    with open("session_metadata.txt", "w") as f:
        f.write(ua)

    csrf = next((c.value for c in L.context._session.cookies if c.name == 'csrftoken'), "")
    
    # Headers Profissionais (PadrÃ£o Scrapers Grandes - 2026)
    headers = {
        'User-Agent': ua,
        'X-CSRFToken': csrf,
        'X-IG-App-ID': '936619743392459',
        'X-ASBD-ID': '129477',
        'X-IG-WWW-Claim': '0',
        'X-Requested-With': 'XMLHttpRequest',
        'Accept': '*/*',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Origin': 'https://www.instagram.com',
        'Referer': 'https://www.instagram.com/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'X-Instagram-AJAX': '1', # Importante para chamadas AJAX
    }
    
    L.context._session.headers.update(headers)
    logging.debug(f"Headers Sincronizados (ASBD: 129477) com UA: {ua[:40]}...")

def verifica_sessao_salva():
    try:
        arquivos = [f for f in os.listdir(".") if f.startswith("session_") and not f.endswith(".txt")]
        if arquivos:
            filename = arquivos[0]
            username = filename.replace("session_", "")
            L.load_session_from_file(username, filename=filename)
            injetar_headers_seguranca() # Carrega o UA salvo e injeta headers
            username_validado = L.test_login()
            if username_validado:
                L.context.username = username_validado
                logging.info(f"Sess├úo de {username_validado} restaurada!")
                atualizar_status(f"CONECTADO: {username_validado}", "green")
                return True
            logging.warning("Sess├úo salva encontrada, mas inv├ílida/expirada.")
    except Exception as e:
        logging.error(f"Erro ao restaurar: {str(e)}")
    return False

def login_thread():
    stop_event.clear()
    if verifica_sessao_salva():
        return
    if not SELENIUM_AVAILABLE:
        atualizar_status("Erro: Selenium n├úo encontrado.", "red")
        return
    atualizar_status("Iniciando Chrome Visual...", "#f39c12")
    try:
        options = Options()
        # NUNCA usar headless para evitar detec├º├úo
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.get("https://www.instagram.com/accounts/login/")
        atualizar_status("FA├çA LOGIN NO CHROME!", "#3498db")
        # Espera pelos cookies sessionid, ds_user_id e rur
        cookies_encontrados = False
        for _ in range(600):
            if stop_event.is_set():
                atualizar_status("Operacao cancelada.", "yellow")
                try:
                    driver.quit()
                except:
                    pass
                return
            time.sleep(1)
            try:
                cks = driver.get_cookies()
                names = [c['name'] for c in cks]
                if "sessionid" in names and "ds_user_id" in names and "rur" in names:
                    cookies_encontrados = True
                    break
            except:
                break
        if not cookies_encontrados:
            atualizar_status("Login incompleto.", "red")
            try:
                driver.quit()
            except:
                pass
            return
        # 1. CAPTURA O USER-AGENT EXATO DO NAVEGADOR
        user_agent_real = driver.execute_script("return navigator.userAgent")
        cookies_finais = driver.get_cookies()
        # N├âO FECHAMOS O DRIVER AINDA para evitar invalida├º├úo de cookies pelo Selenium
        atualizar_status("Sincronizando Identidade...", "#f39c12")
        # 2. LIMPA E INJETA COOKIES NO INSTALOADER
        L.context._session.cookies.clear()
        for c in cookies_finais:
            domain = c['domain'] if 'domain' in c else '.instagram.com'
            L.context._session.cookies.set(c['name'], c['value'], domain=domain, path=c.get('path', '/'))
        # 3. INJETA HEADERS USANDO O UA CAPTURADO
        injetar_headers_seguranca(user_agent_real)
        # 4. VALIDA├ç├âO NATIVA
        # O Instaloader s├│ considera login v├ílido quando context.username est├í definido.
        username_final = L.test_login()
        if not username_final:
            raise instaloader.exceptions.LoginRequiredException(
                "Cookies capturados, mas a sess├úo n├úo foi validada pelo Instaloader."
            )
        L.context.username = username_final
        L.save_session_to_file(f"session_{username_final}")
        atualizar_status(f"CONECTADO: {username_final}", "green")
        logging.info(f"Sess├úo validada nativamente via Instaloader para {username_final}")
        # AGORA SIM FECHAMOS O DRIVER
        try:
            driver.quit()
        except:
            pass
    except Exception as e:
        logging.error(f"Erro no login_thread: {str(e)}", exc_info=True)
        atualizar_status(f"Erro: {str(e)}", "red")

def coletar_thread(perfil, tipo_coleta, limite_maximo=None):
    stop_event.clear()
    if _check_cooldown():
        return
    perfil_normalizado = normalizar_usuario_instagram(perfil)
    if not perfil_normalizado:
        atualizar_status("Informe um @usuario ou URL valida do Instagram.", "red")
        return

    if tipo_coleta == "seguidores":
        rotulo_tipo = "seguidores"
    else:
        rotulo_tipo = "seguindo"

    atualizar_status(f"Coletando {rotulo_tipo} de {perfil_normalizado}...", "#f39c12")
    try:
        # Tenta carregar o perfil - Isso vai dizer se a sessao e valida
        profile = instaloader.Profile.from_username(L.context, perfil_normalizado)
        if tipo_coleta == "seguidores":
            perfis = profile.get_followers()
        else:
            perfis = profile.get_followees()

        dados.clear()
        count = 0
        for follower in perfis:
            if stop_event.is_set():
                atualizar_status(f"Coleta parada. {count} perfis processados.", "yellow")
                return
            _rate_limit_guard()
            dados.append({
                "usuario": follower.username,
                "nome": follower.full_name,
                "follower_obj": follower
            })
            count += 1
            if count % 10 == 0:
                atualizar_status(f"{count} {rotulo_tipo} detectados...")

            if limite_maximo and count >= limite_maximo:
                break

            # Delay aleatorio para reduzir risco de bloqueio
            time.sleep(random.uniform(SAFE_DELAY_MIN, SAFE_DELAY_MAX))
            if BATCH_PAUSE_EVERY and count % BATCH_PAUSE_EVERY == 0:
                atualizar_status(f"Pausa de seguranca ({BATCH_PAUSE_SECONDS}s)...")
                time.sleep(BATCH_PAUSE_SECONDS)

        atualizar_status(f"{len(dados)} {rotulo_tipo} prontos!", "green")
        if auto_extrair_var.get():
            extrair_bio_thread()
    except instaloader.exceptions.LoginRequiredException:
        atualizar_status("SESSAO EXPIRADA! Faca login novamente.", "red")
        logging.error("Sessao expirada durante coleta.")
    except Exception as e:
        msg = str(e)
        if "429" in msg or "Too Many Requests" in msg:
            until = _set_cooldown(COOLDOWN_MINUTES)
            resume_at = time.strftime("%H:%M", time.localtime(until))
            atualizar_status(f"Limite do Instagram. Aguarde ate {resume_at}.", "red")
            logging.error(f"Rate limit: {msg}")
            return
        atualizar_status(f"Erro: {msg}", "red")
        logging.error(f"Erro na coleta: {msg}")
def extrair_bio_thread():
    stop_event.clear()
    if _check_cooldown():
        return
    if not dados:
        atualizar_status("Erro: Colete perfis primeiro.", "red")
        return

    atualizar_status("Extraindo Bios (ritmo seguro)...", "#f39c12")
    count = 0
    total = len(dados)
    
    try:
        for d in dados:
            if stop_event.is_set():
                atualizar_status(f"Extracao parada. {count}/{total} perfis processados.", "yellow")
                return
            count += 1
            user_obj = d["follower_obj"]
            _rate_limit_guard()
            bio = user_obj.biography
            
            email, telefone = extrair_contatos(bio)
            d["email"] = email
            d["telefone"] = telefone
            
            if count % 5 == 0:
                atualizar_status(f"Progresso: {count}/{total}")
            
            time.sleep(random.uniform(1.8, 3.5)) # Delay para evitar bloqueio de bio

        atualizar_status("EXTRAÃ‡ÃƒO CONCLUÃDA!", "green")
    except Exception as e:
        atualizar_status(f"Erro na Bio: {str(e)}", "red")

# FunÃ§Ãµes de gatilho
def login_instagram(): threading.Thread(target=login_thread, daemon=True).start()
def coletar_perfis():
    limite_texto = entry_limite.get().strip()
    limite = None
    if limite_texto:
        if not limite_texto.isdigit() or int(limite_texto) <= 0:
            atualizar_status("Limite invalido. Use numero inteiro positivo ou deixe vazio.", "red")
            return
        limite = int(limite_texto)

    threading.Thread(
        target=coletar_thread,
        args=(entry_perfil.get(), tipo_coleta_var.get(), limite),
        daemon=True
    ).start()
def extrair_bio(): threading.Thread(target=extrair_bio_thread, daemon=True).start()
def abrir_navegador_login(): webbrowser.open("https://www.instagram.com/")
def parar_operacao():
    stop_event.set()
    atualizar_status("Sinal de parada enviado...", "yellow")

def salvar_csv():
    if not dados: return
    pd.DataFrame([{"usuario": d["usuario"], "nome": d.get("nome", ""), "email": d.get("email",""), "telefone": d.get("telefone","")} for d in dados]).to_csv("leads_instagram.csv", index=False)
    atualizar_status("Salvo em CSV!", "green")

def salvar_excel():
    if not dados: return
    pd.DataFrame([{"usuario": d["usuario"], "nome": d.get("nome", ""), "email": d.get("email",""), "telefone": d.get("telefone","")} for d in dados]).to_excel("leads_instagram.xlsx", index=False)
    atualizar_status("Salvo em Excel!", "green")

# Interface UI
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title(f"InstaLead Machine - {VERSION}")
app.geometry("500x680")

ctk.CTkLabel(app, text="InstaLead Machine", font=("Arial", 22, "bold")).pack(pady=10)
ctk.CTkLabel(app, text=f"VersÃ£o de CorreÃ§Ã£o CrÃ­tica {VERSION}", font=("Arial", 10)).pack()

ctk.CTkButton(app, text="0. Abrir Instagram no Chrome", command=abrir_navegador_login, width=250, fg_color="#3498db").pack(pady=5)
ctk.CTkButton(app, text="1. Capturar SessÃ£o Conecta", command=login_instagram, width=250, fg_color="#d35400").pack(pady=10)

entry_perfil = ctk.CTkEntry(app, placeholder_text="Perfil Alvo (ex: neymarjr)", width=250)
entry_perfil.pack(pady=5)

tipo_coleta_var = ctk.StringVar(value="seguindo")
ctk.CTkLabel(app, text="Tipo de coleta", font=("Arial", 12)).pack(pady=(8, 2))
ctk.CTkSegmentedButton(
    app,
    values=["seguindo", "seguidores"],
    variable=tipo_coleta_var,
    width=250
).pack(pady=4)

entry_limite = ctk.CTkEntry(app, placeholder_text="Limite (opcional). Vazio = todos", width=250)
entry_limite.pack(pady=5)

auto_extrair_var = ctk.BooleanVar(value=True)
ctk.CTkCheckBox(app, text="Extrair email/telefone automaticamente", variable=auto_extrair_var).pack(pady=4)

ctk.CTkButton(app, text="2. Iniciar Coleta de Dados", command=coletar_perfis, width=250).pack(pady=10)
ctk.CTkButton(app, text="3. Extrair Contatos das Bios", command=extrair_bio, width=250).pack(pady=10)
ctk.CTkButton(app, text="4. Parar Operacao", command=parar_operacao, width=250, fg_color="#c0392b").pack(pady=5)

frame = ctk.CTkFrame(app, fg_color="transparent")
frame.pack(pady=5)
ctk.CTkButton(frame, text="Exportar CSV", command=salvar_csv, width=120).pack(side="left", padx=5)
ctk.CTkButton(frame, text="Exportar Excel", command=salvar_excel, width=120).pack(side="right", padx=5)

status = ctk.CTkLabel(app, text="Aguardando Login...", font=("Arial", 15), text_color="#f39c12")
status.pack(pady=20)

# Inicia tentando restaurar
threading.Thread(target=verifica_sessao_salva, daemon=True).start()

app.mainloop()








