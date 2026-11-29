"""
Voice AI Chatbot
================

Assistente de voz em Python: ouve pelo microfone, transcreve a fala
(Google Speech Recognition), gera a resposta com a API da OpenAI e
responde em voz alta com edge-tts (vozes neurais, sem playsound).

Diga "sair" para encerrar.

Autor: Felipe Pinheiro — ByteCerto

Motor de voz: usa edge-tts se estiver instalado (recomendado, vozes neurais).
Sem edge-tts, cai para gTTS — mas a reprodução nunca usa playsound:
    pip install edge-tts pygame   # opcional, melhora a qualidade da voz
"""

import asyncio
import logging
import os
import platform
import shutil
import subprocess
import tempfile
import time

try:
    import edge_tts
except ImportError:  # mantém compatibilidade com o requirements.txt atual
    edge_tts = None

import speech_recognition as sr
from dotenv import load_dotenv
from openai import OpenAI

# ---------------------------------------------------------------------------
# Configuração (lida do arquivo .env — nunca coloque chaves direto no código)
# ---------------------------------------------------------------------------
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
IDIOMA_FALA = os.getenv("SPEECH_LANGUAGE", "pt-BR")  # reconhecimento de voz
IDIOMA_VOZ = os.getenv("VOICE_LANGUAGE", "pt-br")  # compatibilidade com versão anterior
MAX_HISTORICO = int(os.getenv("MAX_HISTORY", "20"))  # mensagens guardadas na conversa
LOG_FILE = os.getenv("LOG_FILE", "chatbot.log")
PALAVRA_SAIR = "sair"

# Vozes neurais do edge-tts. VOICE_NAME permite escolher qualquer voz diretamente.
VOZES = {
    "pt-br": "pt-BR-FranciscaNeural",
    "pt-br-feminina": "pt-BR-FranciscaNeural",
    "pt-br-masculina": "pt-BR-AntonioNeural",
    "pt-pt": "pt-PT-RaquelNeural",
    "en-us": "en-US-JennyNeural",
}
chave_idioma = str(IDIOMA_VOZ).strip().lower().replace("_", "-")
VOZ = os.getenv("VOICE_NAME") or VOZES.get(chave_idioma, VOZES["pt-br"])
TAXA_VOZ = os.getenv("VOICE_RATE", "+0%")  # ex.: "+10%" para falar mais rápido

PROMPT_SISTEMA = (
    "Você é um assistente virtual de voz que conversa com as pessoas em português. "
    "Responda de forma educada, clara e objetiva, com frases curtas e naturais para "
    "serem faladas em voz alta. Não use listas, emojis nem formatação."
)

# Log com data/hora no console e acumulado no arquivo, para consultar erros depois
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%d/%m/%Y %H:%M:%S",
    handlers=[logging.StreamHandler(), logging.FileHandler(LOG_FILE, encoding="utf-8")],
)
log = logging.getLogger("voice-chatbot")

cliente_openai = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
recognizer = sr.Recognizer()
historico: list[dict] = []  # conversa com a IA (sem o prompt de sistema)


# ---------------------------------------------------------------------------
# Inteligência artificial
# ---------------------------------------------------------------------------
def responder(comando: str) -> str:
    """Envia a fala do usuário para a OpenAI, mantendo o histórico da conversa."""
    if cliente_openai is None:
        log.error("OPENAI_API_KEY não configurada no .env.")
        return "Desculpe, a chave da OpenAI não está configurada."

    pergunta = {"role": "user", "content": comando}
    mensagens = [{"role": "system", "content": PROMPT_SISTEMA}] + historico + [pergunta]

    try:
        resposta = cliente_openai.chat.completions.create(
            model=OPENAI_MODEL, messages=mensagens, timeout=30
        )
        texto = (resposta.choices[0].message.content or "").strip()
        texto = " ".join(texto.split())  # tira quebras de linha para a fala fluir
    except Exception as erro:  # noqa: BLE001
        log.error("Erro ao gerar resposta: %s", erro)
        return "Desculpe, ocorreu um erro ao processar sua mensagem."

    # Só guarda no histórico quando houve resposta; limita custo e tamanho.
    # Mantém um número par de mensagens para nunca cortar um par no meio.
    historico.extend([pergunta, {"role": "assistant", "content": texto}])
    limite = max(2, MAX_HISTORICO - MAX_HISTORICO % 2)  # par e >= 2
    del historico[:-limite]
    return texto


# ---------------------------------------------------------------------------
# Voz — edge-tts (fallback gTTS) + reprodução multiplataforma, sem playsound
# ---------------------------------------------------------------------------
def _tocar_pygame(caminho: str) -> bool:
    """Toca o MP3 com pygame.mixer, disponível nos três sistemas."""
    try:
        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        import pygame
    except ImportError:
        return False
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(caminho)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
        return True
    except Exception as erro:  # dispositivo de áudio indisponível, etc.
        log.warning("pygame não reproduziu o áudio: %s", erro)
        return False


def _tocar_sistema(caminho: str) -> bool:
    """Fallback: players nativos do sistema (nenhum usa GStreamer)."""
    sistema = platform.system()
    if sistema == "Darwin":  # macOS
        comandos = [
            ["afplay", caminho],
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", caminho],
        ]
    elif sistema == "Windows":
        # Atenção: System.Media.SoundPlayer só toca WAV; o áudio aqui é MP3.
        # Por isso priorizamos players que suportam MP3 e, por fim, o player
        # padrão do sistema via `start /wait`.
        comandos = [
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", caminho],
            ["vlc", "-I", "dummy", "--play-and-exit", caminho],
            ["cmd", "/c", "start", "", "/wait", caminho],
        ]
    else:  # Linux / BSD
        comandos = [
            ["paplay", caminho],
            ["aplay", caminho],
            ["mpg123", "-q", caminho],
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", caminho],
            ["vlc", "-I", "dummy", "--play-and-exit", caminho],
            ["xdg-open", caminho],
        ]

    for comando in comandos:
        executavel = shutil.which(comando[0])
        if not executavel:
            continue
        try:
            subprocess.run(
                [executavel, *comando[1:]],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
        except (subprocess.CalledProcessError, OSError):
            continue
    return False


def _gerar_audio(texto: str, caminho: str) -> None:
    """Gera o MP3: edge-tts (preferencial) ou gTTS (fallback)."""
    if edge_tts is not None:
        asyncio.run(
            edge_tts.Communicate(texto, VOZ, rate=TAXA_VOZ).save(caminho)
        )
    else:
        from gtts import gTTS  # já presente no requirements.txt do repositório

        lang_gtts = "pt" if str(IDIOMA_VOZ).lower().startswith("pt") else IDIOMA_VOZ
        gTTS(texto, lang=lang_gtts).save(caminho)


def falar(texto: str) -> None:
    """Gera a voz, reproduz e apaga o áudio temporário.

    No Linux, o antigo playsound 1.2.2 falhava por depender de GStreamer.
    Aqui a reprodução usa pygame e, na falta dele, players nativos.
    """
    if not texto:
        return
    log.info("Assistente: %s", texto)
    caminho = os.path.join(tempfile.gettempdir(), f"voice_chatbot_{os.getpid()}.mp3")
    reproduzido = False
    try:
        _gerar_audio(texto, caminho)
        reproduzido = _tocar_pygame(caminho) or _tocar_sistema(caminho)
        if not reproduzido:
            log.error(
                "Não foi possível reproduzir o áudio. Instale pygame (pip install pygame) "
                "ou ffmpeg. Áudio salvo em: %s", caminho
            )
    except Exception as erro:  # noqa: BLE001 — sem internet, voz inválida etc.
        log.error("Erro ao gerar a voz: %s", erro)
    finally:
        # Se não deu para tocar, mantemos o arquivo para o usuário reproduzir.
        if reproduzido:
            try:
                if os.path.exists(caminho):
                    os.remove(caminho)
            except OSError as erro:  # no Windows o arquivo pode ficar preso por um instante
                log.warning("Não foi possível apagar o áudio temporário: %s", erro)


def verificar_microfone() -> bool:
    """Testa se existe dispositivo de entrada antes de entrar no loop."""
    try:
        with sr.Microphone() as fonte:
            dispositivo = getattr(fonte, "device", "padrão")
            log.info("Microfone disponível (dispositivo: %s).", dispositivo)
        return True
    except AttributeError as erro:  # SpeechRecognition usa AttributeError para PyAudio ausente
        log.error("PyAudio não encontrado (SpeechRecognition): %s", erro)
        log.error("Instale em Linux: sudo apt install portaudio19-dev && pip install pyaudio")
    except ImportError as erro:  # PyAudio ausente em versões antigas
        log.error("PyAudio não encontrado: %s", erro)
    except OSError as erro:  # sem dispositivo de entrada / pulseaudio parado
        log.error("Nenhum dispositivo de entrada disponível: %s", erro)
    except Exception as erro:  # noqa: BLE001 — falhas específicas de drivers
        log.error("Falha ao abrir o microfone: %s", erro)
    log.error("Em Linux instale: sudo apt install portaudio19-dev && pip install pyaudio")
    log.error("Se estiver em container/VM, é preciso expor um dispositivo de áudio.")
    return False


def ouvir() -> str:
    """Escuta o microfone e devolve o texto reconhecido (minúsculo) ou '' se falhar."""
    try:
        with sr.Microphone() as fonte:
            log.info("Ouvindo...")
            try:
                recognizer.adjust_for_ambient_noise(fonte, duration=0.5)
            except (OSError, sr.WaitTimeoutError) as erro:
                log.warning("Não foi possível calibrar o ruído ambiente: %s", erro)
            try:
                audio = recognizer.listen(fonte, timeout=10, phrase_time_limit=15)
            except sr.WaitTimeoutError:
                log.info("Nenhuma fala detectada a tempo; tentando novamente.")
                return ""
    except (ImportError, OSError) as erro:
        log.error("Falha ao acessar o microfone: %s", erro)
        return ""
    try:
        comando = recognizer.recognize_google(audio, language=IDIOMA_FALA).lower()
        log.info("Você disse: %s", comando)
        return comando
    except sr.UnknownValueError:
        log.info("Não entendi o que você disse.")
    except sr.RequestError as erro:
        log.error("Serviço de reconhecimento de voz indisponível (verifique a internet): %s", erro)
    return ""


# ---------------------------------------------------------------------------
# Loop principal
# ---------------------------------------------------------------------------
def main() -> None:
    if not OPENAI_API_KEY:
        log.warning("OPENAI_API_KEY não encontrada no .env — as respostas da IA ficarão indisponíveis.")

    if not verificar_microfone():
        log.error("Encerrando: microfone indisponível.")
        return

    print("=" * 54)
    print("CHATBOT DE VOZ".center(54))
    print(f'Diga "{PALAVRA_SAIR}" para encerrar'.center(54))
    print("=" * 54)
    falar("Olá! Sou seu assistente virtual. Como posso te ajudar?")

    try:
        while True:
            comando = ouvir()
            if not comando:
                continue
            if PALAVRA_SAIR in comando.split():
                falar("Até logo!")
                break
            falar(responder(comando))
    except KeyboardInterrupt:
        log.info("Chatbot encerrado pelo usuário.")


if __name__ == "__main__":
    main()
