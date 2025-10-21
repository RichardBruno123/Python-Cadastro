from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time
import yagmail
import os
import glob

# CONFIGURAÇÕES
URL = "https://desafio-rpa-946177071851.us-central1.run.app"
USUARIO = "richard.silva"
SENHA = "avbi7ffrazXAvw10Rlai"

# Define o diretório de download usando a variável de ambiente
DOWNLOAD_DIR = os.path.join(os.path.expanduser('~'), 'Downloads')
CAMINHO_PLANILHA = os.path.join(DOWNLOAD_DIR, "funcionarios.xlsx")

EMAIL_DESTINO = "richard_bruno@msn.com"
EMAIL_RETORNO = "richardbruno670@gmail.com"
SENHA_EMAIL = "suarnghtgicbmtovdd"

# LOG
log = []

def registrar_log(mensagem):
    print(mensagem)
    log.append(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {mensagem}")

# RESILIÊNCIA
def garantir_elemento(by, valor, tentativas=5, intervalo=3):
    for tentativa in range(tentativas):
        try:
            elemento = driver.find_element(by, valor)
            return elemento
        except:
            registrar_log(f"Tentativa {tentativa+1}: elemento '{valor}' não encontrado. Recarregando...")
            driver.refresh()
            time.sleep(intervalo)
    raise Exception(f"Elemento '{valor}' não encontrado após {tentativas} tentativas.")

# CONFIGURA AS OPÇÕES DO CHROME PARA O DOWNLOAD
chrome_options = Options()
chrome_options.add_experimental_option("prefs", {
    "download.default_directory": DOWNLOAD_DIR,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
})

# INICIA NAVEGADOR
driver = webdriver.Chrome(options=chrome_options)
driver.get(URL)
time.sleep(2)
registrar_log("Acesso à URL realizado.")

# LOGIN
try:
    garantir_elemento(By.ID, "username").send_keys(USUARIO)
    garantir_elemento(By.ID, "password").send_keys(SENHA)
    garantir_elemento(By.ID, "loginBtn").click()
    time.sleep(3)
    registrar_log("Login realizado com sucesso.")
except Exception as e:
    registrar_log(f"Erro no login: {str(e)}")
    driver.quit()
    exit()

# BAIXAR PLANILHA
try:
    botao_download = garantir_elemento(By.XPATH, "//button")
    driver.execute_script("arguments.click();", botao_download)
    registrar_log("Botão 'Baixar Planilha' clicado com sucesso.")
except Exception as e:
    registrar_log(f"Erro ao clicar no botão de download: {str(e)}")
    driver.quit()
    exit()

# AGUARDA O DOWNLOAD
download_finalizado = False
tempo_inicial = time.time()
while time.time() - tempo_inicial < 30:
    arquivos_baixados = glob.glob(os.path.join(DOWNLOAD_DIR, "*.xlsx"))
    if arquivos_baixados:
        arquivo_recente = max(arquivos_baixados, key=os.path.getctime)
        if not os.path.basename(arquivo_recente) == "funcionarios.xlsx":
            os.rename(arquivo_recente, os.path.join(DOWNLOAD_DIR, "funcionarios.xlsx"))
        download_finalizado = True
        registrar_log(f"Planilha baixada e salva como 'funcionarios.xlsx'.")
        break
    time.sleep(1)

if not download_finalizado:
    registrar_log("Erro: Download da planilha não concluído dentro do tempo limite.")
    driver.quit()
    exit()

# LER PLANILHA
try:
    df = pd.read_excel(CAMINHO_PLANILHA)
    registrar_log(f"{len(df)} registros encontrados na planilha.")
except Exception as e:
    registrar_log(f"Erro ao ler planilha: {str(e)}")
    driver.quit()
    exit()

# ACESSAR TELA DE CADASTRO
try:
    garantir_elemento(By.XPATH, "//a[contains(@href, '/funcionarios/cadastrar')]").click()
    time.sleep(2)
except Exception as e:
    registrar_log(f"Erro ao acessar tela de cadastro: {str(e)}")
    driver.quit()
    exit()

# CADASTRO DOS FUNCIONÁRIOS
for i, row in df.iterrows():
    try:
        garantir_elemento(By.NAME, "nome").send_keys(row["Nome"])
        garantir_elemento(By.NAME, "sobrenome").send_keys(row["Sobrenome"])
        garantir_elemento(By.NAME, "cargo").send_keys(row["Cargo"])
        garantir_elemento(By.NAME, "empresa").send_keys(row["Empresa"])
        garantir_elemento(By.NAME, "endereco").send_keys(row["Endereço"])
        garantir_elemento(By.NAME, "telefone").send_keys(str(row["Telefone"]))
        garantir_elemento(By.NAME, "email").send_keys(row["Email"])
        garantir_elemento(By.XPATH, "//button").click()
        time.sleep(2)
        registrar_log(f"Funcionário {row['Nome']} {row['Sobrenome']} cadastrado com sucesso.")
        driver.refresh()
        time.sleep(2)
    except Exception as e:
        registrar_log(f"Erro ao cadastrar {row['Nome']}: {str(e)}")

# FINALIZAR SESSÃO
try:
    garantir_elemento(By.XPATH, "//button").click()
    registrar_log("Sessão encerrada.")
except Exception as e:
    registrar_log(f"Erro ao encerrar sessão: {str(e)}")

driver.quit()

# ENVIO DE LOG POR E-MAIL
try:
    yag = yagmail.SMTP(user=EMAIL_RETORNO, password=SENHA_EMAIL)
    yag.send(to=EMAIL_DESTINO, subject="Log de Execução RPA", contents="\n".join(log))
    registrar_log("Log enviado por e-mail com sucesso.")
except Exception as e:
    registrar_log(f"Erro ao enviar e-mail: {str(e)}")
