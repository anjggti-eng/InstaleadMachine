import instaloader
import os

def create_manual_session(username, sessionid, ds_user_id, csrftoken, mid, ig_did, datr):
    L = instaloader.Instaloader()
    
    # Define os cookies necessários para o Instaloader
    L.context._session.cookies.set('sessionid', sessionid, domain='.instagram.com', path='/')
    L.context._session.cookies.set('ds_user_id', ds_user_id, domain='.instagram.com', path='/')
    L.context._session.cookies.set('csrftoken', csrftoken, domain='.instagram.com', path='/')
    L.context._session.cookies.set('mid', mid, domain='.instagram.com', path='/')
    L.context._session.cookies.set('ig_did', ig_did, domain='.instagram.com', path='/')
    L.context._session.cookies.set('datr', datr, domain='.instagram.com', path='/')
    
    # User-Agent idêntico ao do log do usuário
    L.context._session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
        'X-CSRFToken': csrftoken,
        'Referer': 'https://www.instagram.com/',
        'X-IG-App-ID': '936619743392459', # App ID padrão do Instagram Web
        'X-Requested-With': 'XMLHttpRequest'
    })
    
    print(f"Injetando cookies para {username}...")
    filename = f"session_{username}"
    L.save_session_to_file(filename)
    print(f"Sucesso! Sessão salva em {filename}")
    return True

if __name__ == "__main__":
    user = "SambaShop.BR"
    sid = "77500929460%3AYid0Ms9KMJa19J%3A1%3AAYg3MZ9J4cnrAcr-awh1N7tsoMb9QtkKw7VuofyXHg"
    uid = "77500929460"
    csrf = "EVOIVVCj6Bf1PSIMtPkRc6"
    mid = "aa8PNQALAAHxQ6pWC3wujqKnIOtq"
    did = "FDBA896C-6661-4429-A4B9-7129883FBB45"
    datr = "NQ-vaWbupPU_-w83pZ3KNqjA"
    
    create_manual_session(user, sid, uid, csrf, mid, did, datr)
