import os
import re
import shutil
import subprocess
import time
from collections import deque
from pathlib import Path
from tkinter import Tk, filedialog

# ---------------- CONFIGURAÇÕES ----------------
SUFIXO_CORTE = "_corte"            # Nome que vai no final do arquivo cortado
MODO_PADRAO = "1"                  # Corte: 1 = rápido (sem perder qualidade), 2 = preciso (corte exato)
QUALIDADE_CRF = 18                 # Girar/espelhar: 18 = quase sem perda (menor número = mais qualidade e arquivo maior)
AUDIO_KBPS_COMPRESSAO = 128        # Qualidade do áudio ao comprimir
BITRATE_MINIMO_KBPS = 150          # Abaixo disso o vídeo fica muito ruim: o programa avisa
PASTA_DO_CODIGO = Path(__file__).resolve().parent

# Formatos de tempo: nome -> (descrição, exemplo, partes separadas por ":")
FORMATO_MINUTOS = ("Minutos e segundos", "5:01", 2)
FORMATO_SEGUNDOS = ("Só segundos", "301", 1)
FORMATO_HORAS = ("Horas, minutos e segundos", "1:01:00", 3)

# Filtros do ffmpeg para girar e espelhar
GIROS = {
    "1": ("90 graus para a direita (horário)", "transpose=1"),
    "2": ("90 graus para a esquerda (anti-horário)", "transpose=2"),
    "3": ("180 graus (de cabeça para baixo)", "hflip,vflip"),
}
ESPELHOS = {
    "1": ("Espelhar na horizontal (esquerda vira direita)", "hflip"),
    "2": ("Espelhar na vertical (cima vira baixo)", "vflip"),
}

# ---------------- SOM FINAL (OPCIONAL) ----------------
try:
    import sons
except ImportError:
    sons = None


class SairDoPrograma(Exception):
    """Usada quando o usuário escolhe sair em algum menu do corte."""


def avisar_fim():
    """Toca o aviso sonoro, se o sons.py estiver na mesma pasta."""
    if sons is not None and hasattr(sons, "avisar"):
        try:
            sons.avisar()
        except Exception:
            pass


# ---------------- FUNÇÕES GERAIS ----------------
def achar_ffmpeg():
    """Procura o FFmpeg instalado ou o do imageio-ffmpeg."""
    caminho = shutil.which("ffmpeg")
    if caminho:
        return caminho
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


FFMPEG = achar_ffmpeg()


def formatar_tempo(segundos):
    """Mostra o tempo no formato 'X min Y s'."""
    minutos = int(segundos // 60)
    return f"{minutos} min {int(segundos % 60)} s"


def escolher_video():
    """Abre a janela do Windows para escolher o vídeo. Devolve Path ou None."""
    janela = Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha o vídeo",
        initialdir=PASTA_DO_CODIGO,
        filetypes=[
            ("Vídeos", "*.mp4 *.mkv *.avi *.mov *.webm *.wmv *.flv *.m4v"),
            ("Todos os arquivos", "*.*"),
        ],
    )
    janela.destroy()
    return Path(caminho) if caminho else None


def ler_duracao(caminho):
    """Lê a duração do vídeo em segundos usando o ffmpeg."""
    resultado = subprocess.run([FFMPEG, "-i", str(caminho)], capture_output=True, text=True, errors="replace")
    achou = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", resultado.stderr)
    if not achou:
        return 0
    horas, minutos, segundos = achou.groups()
    return int(horas) * 3600 + int(minutos) * 60 + float(segundos)


def caminho_saida(original, sufixo):
    """Cria o nome do arquivo novo (.mp4), sem sobrescrever nada."""
    novo = original.with_name(f"{original.stem}_{sufixo}.mp4")
    contador = 2
    while novo.exists():
        novo = original.with_name(f"{original.stem}_{sufixo}_{contador}.mp4")
        contador += 1
    return novo


def executar_ffmpeg(argumentos, duracao, rotulo):
    """Roda o ffmpeg mostrando a porcentagem. Devolve True se deu certo."""
    comando = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-progress", "pipe:1", "-nostats"] + argumentos
    processo = subprocess.Popen(
        comando, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"
    )
    ultimas_linhas = deque(maxlen=8)
    for linha in processo.stdout:
        linha = linha.strip()
        if linha.startswith(("out_time_us=", "out_time_ms=")):
            valor = linha.split("=")[1]
            if valor.lstrip("-").isdigit() and duracao > 0:
                atual = int(valor) / 1_000_000
                porcentagem = max(0, min(100, atual / duracao * 100))
                print(f"\r{rotulo}: {porcentagem:5.1f}%", end="", flush=True)
        elif "=" not in linha:
            ultimas_linhas.append(linha)
    processo.wait()
    print()
    if processo.returncode != 0:
        print("ERRO do ffmpeg:")
        for linha in ultimas_linhas:
            print("  ", linha)
        return False
    return True


# ---------------- 1 - EDITAR (CORTAR) ----------------
def ler_tempo(texto):
    """Converte 301, 5:01 ou 1:05:01 em segundos."""
    segundos = 0
    for parte in texto.split(":"):
        segundos = segundos * 60 + float(parte)
    return segundos


def escolher_outro_formato():
    """Submenu: segundos ou horas. Devolve o formato ou None para voltar."""
    print("\nOutros formatos:")
    print(f"1 - {FORMATO_SEGUNDOS[0]} (exemplo: {FORMATO_SEGUNDOS[1]})")
    print(f"2 - {FORMATO_HORAS[0]} (exemplo: {FORMATO_HORAS[1]})")
    print("0 - Voltar")
    while True:
        escolha = input("Escolha: ").strip()
        if escolha == "1":
            return FORMATO_SEGUNDOS
        if escolha == "2":
            return FORMATO_HORAS
        if escolha == "0":
            return None
        print("Opção inválida.")


def digitar_tempo(nome, formato):
    """Pede o tempo no formato escolhido e devolve em segundos."""
    _, exemplo, partes = formato
    while True:
        texto = input(f"{nome} (exemplo: {exemplo}): ").strip()
        if len(texto.split(":")) != partes:
            print(f"ERRO: use o formato escolhido (exemplo: {exemplo}).")
            continue
        try:
            return ler_tempo(texto)
        except ValueError:
            print(f"ERRO: tempo inválido (exemplo: {exemplo}).")


def pedir_ponto(nome, texto_enter):
    """Mostra o menu e devolve o tempo em segundos, ou None se apertar Enter."""
    while True:
        print(f"\n{nome} do corte:")
        print(f"1 - {FORMATO_MINUTOS[0]} (exemplo: {FORMATO_MINUTOS[1]})")
        print("2 - Outros formatos (segundos ou horas)")
        print("3 - Voltar ao menu principal")
        print(f"Enter (sem escolher nada) - {texto_enter}")
        escolha = input("Escolha: ").strip()

        if escolha == "":
            return None
        if escolha == "1":
            return digitar_tempo(nome, FORMATO_MINUTOS)
        if escolha == "2":
            formato = escolher_outro_formato()
            if formato is not None:
                return digitar_tempo(nome, formato)
            continue
        if escolha == "3":
            raise SairDoPrograma
        print("Opção inválida.")


def nome_de_saida_corte(video):
    """Cria um nome novo para o corte, mantendo a extensão original."""
    pasta, nome = os.path.split(video)
    base, extensao = os.path.splitext(nome)
    saida = os.path.join(pasta, f"{base}{SUFIXO_CORTE}{extensao}")
    contador = 2
    while os.path.exists(saida):
        saida = os.path.join(pasta, f"{base}{SUFIXO_CORTE}{contador}{extensao}")
        contador += 1
    return saida


def montar_comando_corte(video, saida, inicio, fim, modo):
    """Monta o comando do FFmpeg conforme o modo escolhido."""
    comando = [FFMPEG, "-y"]
    if modo == "1":
        if inicio is not None:
            comando += ["-ss", str(inicio)]
        comando += ["-i", video]
        if fim is not None:
            comando += ["-t", str(fim - (inicio or 0))]
        comando += ["-c", "copy"]
    else:
        comando += ["-i", video]
        if inicio is not None:
            comando += ["-ss", str(inicio)]
        if fim is not None:
            comando += ["-to", str(fim)]
        comando += ["-c:v", "libx264", "-c:a", "aac"]
    comando.append(saida)
    return comando


def editar_cortar():
    """Corta um trecho do vídeo (início e fim escolhidos pelo usuário)."""
    # Etapa 0: escolher o vídeo
    print("Escolha o vídeo na janela que vai abrir...")
    video = escolher_video()
    if not video:
        print("Nenhum vídeo escolhido.")
        return False
    video = str(video)
    print(f"Vídeo: {video}")

    # Etapa 1: pedir início e fim
    inicio = pedir_ponto("Início", "Começar do início do vídeo")
    fim = pedir_ponto("Fim", "Ir até o final do vídeo")
    if inicio is None and fim is None:
        print("Nada para cortar: informe pelo menos o início ou o fim.")
        return False
    if inicio is not None and fim is not None and fim <= inicio:
        print("ERRO: o fim precisa ser maior que o início.")
        return False

    # Etapa 2: escolher o modo
    print("\n1 - Rápido (sem perder qualidade, o corte pode variar alguns segundos)")
    print("2 - Preciso (corte exato, demora mais)")
    modo = input(f"Escolha 1 ou 2 (vazio = {MODO_PADRAO}): ").strip() or MODO_PADRAO
    if modo not in ("1", "2"):
        print("Opção inválida.")
        return False

    # Etapa 3: cortar
    saida = nome_de_saida_corte(video)
    comando = montar_comando_corte(video, saida, inicio, fim, modo)
    print("\nCortando...")
    resultado = subprocess.run(comando, capture_output=True, text=True)
    if resultado.returncode == 0:
        print(f"OK: arquivo criado: {saida}")
        return True
    print("ERRO: o FFmpeg não conseguiu cortar.")
    print(resultado.stderr[-500:])
    return False


# ---------------- 2 e 3 - GIRAR E ESPELHAR ----------------
def escolher_em_menu(titulo, opcoes):
    """Mostra um submenu e devolve (descrição, filtro) ou None."""
    print(f"\n{titulo}")
    for numero, (descricao, _) in opcoes.items():
        print(f"{numero} - {descricao}")
    print("0 - Voltar")
    escolha = input("Opção: ").strip()
    return opcoes.get(escolha)


def girar_ou_espelhar(opcoes, titulo, sufixo):
    """Aplica um giro ou espelho e salva em um novo arquivo."""
    escolha = escolher_em_menu(titulo, opcoes)
    if not escolha:
        return False
    video = escolher_video()
    if not video:
        print("Nenhum vídeo escolhido.")
        return False
    duracao = ler_duracao(video)
    saida = caminho_saida(video, sufixo)
    argumentos = [
        "-i", str(video), "-vf", escolha[1],
        "-c:v", "libx264", "-crf", str(QUALIDADE_CRF), "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "192k", str(saida),
    ]
    if executar_ffmpeg(argumentos, duracao, "Processando"):
        print(f"OK: {saida}")
        return True
    return False


# ---------------- 4 - COMPRIMIR ----------------
def comprimir():
    """Comprime o vídeo para um tamanho (em MB) escolhido pelo usuário."""
    video = escolher_video()
    if not video:
        print("Nenhum vídeo escolhido.")
        return False
    tamanho_original = video.stat().st_size / (1024 * 1024)
    duracao = ler_duracao(video)
    if duracao <= 0:
        print("ERRO: não consegui ler a duração do vídeo.")
        return False
    print(f"Tamanho atual: {tamanho_original:.1f} MB | Duração: {formatar_tempo(duracao)}")
    try:
        alvo_mb = float(input("Tamanho desejado em MB: ").replace(",", "."))
    except ValueError:
        print("Valor inválido.")
        return False
    if alvo_mb <= 0 or alvo_mb >= tamanho_original:
        print("O tamanho desejado precisa ser menor que o atual e maior que zero.")
        return False

    # Taxa total (kbps) = tamanho em kilobits dividido pela duração; descontamos o áudio
    total_kbps = alvo_mb * 8192 / duracao
    video_kbps = int(total_kbps * 0.97 - AUDIO_KBPS_COMPRESSAO)  # 3% de folga para o contêiner
    if video_kbps < BITRATE_MINIMO_KBPS:
        print(f"AVISO: para {alvo_mb} MB o vídeo ficará com só {max(video_kbps, 0)} kbps e a imagem ficará muito ruim.")
        if input("Continuar mesmo assim? (s/n): ").strip().lower() != "s":
            return False
        video_kbps = max(video_kbps, 50)

    saida = caminho_saida(video, "comprimido")
    arquivo_log = str(PASTA_DO_CODIGO / "_passagem_ffmpeg")
    base = ["-i", str(video), "-c:v", "libx264", "-b:v", f"{video_kbps}k", "-preset", "veryfast",
            "-passlogfile", arquivo_log]

    print("Etapa 1 de 2: analisando o vídeo...")
    if not executar_ffmpeg(base + ["-pass", "1", "-an", "-f", "null", os.devnull], duracao, "Análise"):
        return False
    print("Etapa 2 de 2: comprimindo...")
    sucesso = executar_ffmpeg(
        base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{AUDIO_KBPS_COMPRESSAO}k", str(saida)],
        duracao, "Compressão",
    )
    for arquivo in PASTA_DO_CODIGO.glob("_passagem_ffmpeg*"):
        arquivo.unlink(missing_ok=True)
    if sucesso:
        print(f"OK: {saida} ({saida.stat().st_size / (1024 * 1024):.1f} MB)")
    return sucesso


# ---------------- MENU PRINCIPAL ----------------
ACOES = {
    "1": ("Editar vídeo (cortar)", editar_cortar),
    "2": ("Girar vídeo", lambda: girar_ou_espelhar(GIROS, "Como girar?", "girado")),
    "3": ("Espelhar vídeo", lambda: girar_ou_espelhar(ESPELHOS, "Como espelhar?", "espelhado")),
    "4": ("Comprimir vídeo", comprimir),
}


def main():
    inicio_execucao = time.perf_counter()
    try:
        if not FFMPEG:
            print("Falta instalar o FFmpeg. No terminal, digite: pip install imageio-ffmpeg")
            return
        while True:
            print("\n===== EDITOR DE VÍDEO =====")
            for numero, (descricao, _) in ACOES.items():
                print(f"{numero} - {descricao}")
            print("0 - Sair")
            opcao = input("Opção: ").strip()

            if opcao == "0":
                break
            if opcao not in ACOES:
                print("Opção inválida.")
                continue

            inicio_acao = time.perf_counter()
            try:
                concluiu = ACOES[opcao][1]()
            except SairDoPrograma:
                print("Voltando ao menu.")
                continue
            if concluiu:
                print(f"Tempo desta ação: {formatar_tempo(time.perf_counter() - inicio_acao)}")
                avisar_fim()
    finally:
        print(f"\nTempo total de execução: {formatar_tempo(time.perf_counter() - inicio_execucao)}")


if __name__ == "__main__":
    main()