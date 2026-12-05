import os
import re
import subprocess
import time
from collections import deque
from pathlib import Path
from tkinter import Tk, filedialog

try:
    import imageio_ffmpeg
except ImportError:
    print("Falta instalar imageio-ffmpeg. No terminal, digite: pip install imageio-ffmpeg")
    raise SystemExit

try:
    import sons
except ImportError:
    sons = None

# ---------------- CONFIGURAÇÕES ----------------
QUALIDADE_CRF = 18       # Girar/espelhar: 18 = quase sem perda (menor número = mais qualidade e arquivo maior)
AUDIO_KBPS_COMPRESSAO = 128   # Qualidade do áudio ao comprimir
BITRATE_MINIMO_KBPS = 150     # Abaixo disso o vídeo fica muito ruim: o programa avisa
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
PASTA_DO_CODIGO = Path(__file__).resolve().parent

# Filtros do ffmpeg para cada ação
GIROS = {
    "1": ("90 graus para a direita (horário)", "transpose=1"),
    "2": ("90 graus para a esquerda (anti-horário)", "transpose=2"),
    "3": ("180 graus (de cabeça para baixo)", "hflip,vflip"),
}
ESPELHOS = {
    "1": ("Espelhar na horizontal (esquerda vira direita)", "hflip"),
    "2": ("Espelhar na vertical (cima vira baixo)", "vflip"),
}


# ---------------- FUNÇÕES AUXILIARES ----------------
def formatar_tempo(segundos):
    """Converte segundos para o formato 'X min Y s'."""
    minutos, resto = divmod(int(segundos), 60)
    return f"{minutos} min {resto} s"


def escolher_video():
    """Abre a janela do Windows para escolher o vídeo."""
    janela = Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha o vídeo",
        initialdir=PASTA_DO_CODIGO,
        filetypes=[("Vídeos", "*.mp4 *.mkv *.avi *.mov *.webm *.wmv *.flv *.m4v"), ("Todos", "*.*")],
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
    """Cria o nome do arquivo novo, sem sobrescrever nada."""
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


# ---------------- AÇÕES ----------------
def girar_ou_espelhar(video, filtro, sufixo):
    """Aplica um filtro de giro ou espelho e salva em um novo arquivo."""
    duracao = ler_duracao(video)
    saida = caminho_saida(video, sufixo)
    argumentos = [
        "-i", str(video), "-vf", filtro,
        "-c:v", "libx264", "-crf", str(QUALIDADE_CRF), "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "192k", str(saida),
    ]
    if executar_ffmpeg(argumentos, duracao, "Processando"):
        print(f"OK: {saida}")


def comprimir(video):
    """Comprime o vídeo para um tamanho (em MB) escolhido pelo usuário."""
    tamanho_original = video.stat().st_size / (1024 * 1024)
    duracao = ler_duracao(video)
    if duracao <= 0:
        print("ERRO: não consegui ler a duração do vídeo.")
        return
    print(f"Tamanho atual: {tamanho_original:.1f} MB | Duração: {formatar_tempo(duracao)}")
    try:
        alvo_mb = float(input("Tamanho desejado em MB: ").replace(",", "."))
    except ValueError:
        print("Valor inválido.")
        return
    if alvo_mb <= 0 or alvo_mb >= tamanho_original:
        print("O tamanho desejado precisa ser menor que o atual e maior que zero.")
        return

    # Taxa total (kbps) = tamanho em kilobits dividido pela duração; descontamos o áudio
    total_kbps = alvo_mb * 8192 / duracao
    video_kbps = int(total_kbps * 0.97 - AUDIO_KBPS_COMPRESSAO)  # 3% de folga para o contêiner
    if video_kbps < BITRATE_MINIMO_KBPS:
        print(f"AVISO: para {alvo_mb} MB o vídeo ficará com só {max(video_kbps, 0)} kbps e a imagem ficará muito ruim.")
        if input("Continuar mesmo assim? (s/n): ").strip().lower() != "s":
            return
        video_kbps = max(video_kbps, 50)

    saida = caminho_saida(video, "comprimido")
    arquivo_log = str(PASTA_DO_CODIGO / "_passagem_ffmpeg")
    base = ["-i", str(video), "-c:v", "libx264", "-b:v", f"{video_kbps}k", "-preset", "veryfast",
            "-passlogfile", arquivo_log]

    print("Etapa 1 de 2: analisando o vídeo...")
    if not executar_ffmpeg(base + ["-pass", "1", "-an", "-f", "null", os.devnull], duracao, "Análise"):
        return
    print("Etapa 2 de 2: comprimindo...")
    sucesso = executar_ffmpeg(
        base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{AUDIO_KBPS_COMPRESSAO}k", str(saida)],
        duracao, "Compressão",
    )
    for arquivo in PASTA_DO_CODIGO.glob("_passagem_ffmpeg*"):
        arquivo.unlink(missing_ok=True)
    if sucesso:
        print(f"OK: {saida} ({saida.stat().st_size / (1024 * 1024):.1f} MB)")


# ---------------- MENUS ----------------
def escolher_em_menu(titulo, opcoes):
    """Mostra um submenu e devolve (descrição, filtro) ou None."""
    print(f"\n{titulo}")
    for numero, (descricao, _) in opcoes.items():
        print(f"{numero} - {descricao}")
    print("0 - Voltar")
    escolha = input("Opção: ").strip()
    return opcoes.get(escolha)


def main():
    inicio = time.perf_counter()
    try:
        while True:
            print("\n===== FERRAMENTAS DE VÍDEO =====")
            print("1 - Girar vídeo")
            print("2 - Espelhar vídeo")
            print("3 - Comprimir vídeo")
            print("0 - Sair")
            opcao = input("Opção: ").strip()

            if opcao == "0":
                break
            if opcao not in ("1", "2", "3"):
                print("Opção inválida.")
                continue

            if opcao == "1":
                escolha = escolher_em_menu("Como girar?", GIROS)
            elif opcao == "2":
                escolha = escolher_em_menu("Como espelhar?", ESPELHOS)
            else:
                escolha = True
            if not escolha:
                continue

            video = escolher_video()
            if not video:
                print("Nenhum vídeo escolhido.")
                continue

            inicio_acao = time.perf_counter()
            if opcao == "1":
                girar_ou_espelhar(video, escolha[1], "girado")
            elif opcao == "2":
                girar_ou_espelhar(video, escolha[1], "espelhado")
            else:
                comprimir(video)
            print(f"Tempo desta ação: {formatar_tempo(time.perf_counter() - inicio_acao)}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")
        if sons and hasattr(sons, "avisar"):
            sons.avisar()


if __name__ == "__main__":
    main()