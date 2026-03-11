import flet as ft
import instaloader
import re
import time
import random
import csv
from openpyxl import Workbook

dados = []

def extrair_email(texto):
    regex = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    r = re.findall(regex, texto)
    return r[0] if r else ""

def extrair_tel(texto):
    regex = r"\+?\d[\d\s\-]{8,}"
    r = re.findall(regex, texto)
    return r[0] if r else ""

def extrair_link(texto):
    regex = r"(https?://[^\s]+)"
    r = re.findall(regex, texto)
    return r[0] if r else ""

def main(page: ft.Page):

    page.title = "Instagram Leads Scraper"
    page.theme_mode = "dark"
    page.window_width = 600
    page.window_height = 700

    usuario = ft.TextField(label="Usuário Instagram")
    senha = ft.TextField(label="Senha", password=True)
    alvo = ft.TextField(label="Perfil alvo")

    tipo = ft.Dropdown(
        label="Tipo coleta",
        options=[
            ft.dropdown.Option("seguidores"),
            ft.dropdown.Option("seguindo")
        ],
        value="seguidores"
    )

    progresso = ft.ProgressBar(width=500)
    log = ft.Text()

    def coletar(e):

        dados.clear()

        L = instaloader.Instaloader()

        try:

            log.value = "Login..."
            page.update()

            L.login(usuario.value, senha.value)

            profile = instaloader.Profile.from_username(
                L.context, alvo.value
            )

            if tipo.value == "seguidores":
                lista = profile.get_followers()
            else:
                lista = profile.get_followees()

            total = profile.followers if tipo.value=="seguidores" else profile.followees

            i = 0

            for user in lista:

                bio = user.biography

                email = extrair_email(bio)
                tel = extrair_tel(bio)
                link = extrair_link(bio)

                dados.append([
                    user.username,
                    email,
                    tel,
                    link
                ])

                i += 1

                progresso.value = i / total
                log.value = f"{user.username} | {email}"

                page.update()

                time.sleep(random.uniform(2,5))

        except Exception as erro:

            log.value = f"Erro: {erro}"
            page.update()

    def exportar_csv(e):

        with open("leads_instagram.csv","w",newline="",encoding="utf-8") as f:

            writer = csv.writer(f)

            writer.writerow(["usuario","email","telefone","link"])

            for linha in dados:
                writer.writerow(linha)

        log.value = "CSV salvo!"
        page.update()

    def exportar_excel(e):

        wb = Workbook()
        ws = wb.active

        ws.append(["usuario","email","telefone","link"])

        for linha in dados:
            ws.append(linha)

        wb.save("leads_instagram.xlsx")

        log.value = "Excel salvo!"
        page.update()

    page.add(

        ft.Text("Instagram Leads Scraper", size=30),

        usuario,
        senha,
        alvo,
        tipo,

        ft.ElevatedButton("Coletar dados", on_click=coletar),

        progresso,

        ft.Row([
            ft.ElevatedButton("Exportar CSV", on_click=exportar_csv),
            ft.ElevatedButton("Exportar Excel", on_click=exportar_excel)
        ]),

        log

    )

ft.app(target=main)