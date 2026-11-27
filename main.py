"""
Voice AI Chatbot
================

Assistente de voz em Python: ouve pelo microfone, transcreve a fala
(Google Speech Recognition), gera a resposta com a API da OpenAI e
responde em voz alta (gTTS).

Diga "sair" para encerrar.

Autor: Felipe Pinheiro — ByteCerto
"""

import logging
import os
import tempfile

import speech_recognition as sr
from dotenv import load_dotenv
from gtts import gTTS
from openai import OpenAI
from playsound import playsound

# ---------------------------------------------------------------------------
# Configuração (lida do arquivo .env — nunca coloque chaves direto no código)
# ---------------------------------------------------------------------------
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
IDIOMA_FALA = os.getenv("SPEECH_LANGUAGE", "pt-BR")  # reconhecimento de voz
IDIOMA_VOZ = os.getenv("VOICE_LANGUAGE", "pt-br")  # voz do gTTS
MAX_HISTORICO = int(os.getenv("MAX_HISTORY", "20"))  # mensagens guardadas na conversa
LOG_FILE = os.getenv("LOG_FILE", "chatbot.log")
PALAVRA_SAIR = "sair"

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

    # Só guarda no histórico quando houve resposta; limita custo e tamanho
    historico.extend([pergunta, {"role": "assistant", "content": texto}])
    del historico[:-MAX_HISTORICO]
    return texto


# ---------------------------------------------------------------------------
# Voz
# ---------------------------------------------------------------------------
def falar(texto: str) -> None:
    """Converte o texto em áudio (gTTS), reproduz e apaga o arquivo temporário."""
    if not texto:
        return
    log.info("Assistente: %s", texto)
    caminho = os.path.join(tempfile.gettempdir(), f"voice_chatbot_{os.getpid()}.mp3")
    try:
        gTTS(texto, lang=IDIOMA_VOZ).save(caminho)
        playsound(caminho)
    except Exception as erro:  # noqa: BLE001 — sem internet, sem áudio etc.
        log.error("Erro ao reproduzir a voz: %s", erro)
    finally:
        try:
            if os.path.exists(caminho):
                os.remove(caminho)
        except OSError as erro:  # no Windows o arquivo pode ficar preso por um instante
            log.warning("Não foi possível apagar o áudio temporário: %s", erro)


def ouvir() -> str:
    """Escuta o microfone e devolve o texto reconhecido (minúsculo) ou '' se falhar."""
    with sr.Microphone() as fonte:
        log.info("Ouvindo...")
        recognizer.adjust_for_ambient_noise(fonte)
        audio = recognizer.listen(fonte)
    try:
        comando = recognizer.recognize_google(audio, language=IDIOMA_FALA).lower()
        log.info("Você disse: %s", comando)
        return comando
    except sr.UnknownValueError:
        log.info("Não entendi o que você disse.")
    except sr.RequestError as erro:
        log.error("Serviço de reconhecimento de voz indisponível: %s", erro)
    return ""


# ---------------------------------------------------------------------------
# Loop principal
# ---------------------------------------------------------------------------
def main() -> None:
    if not OPENAI_API_KEY:
        log.warning("OPENAI_API_KEY não encontrada no .env — as respostas da IA ficarão indisponíveis.")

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
