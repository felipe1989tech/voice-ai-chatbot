# 🎙️ Voice AI Chatbot

**🇧🇷 Português** | [🇺🇸 English](#-english)

Assistente de voz em Python que **ouve pelo microfone, entende a fala, responde com inteligência artificial (OpenAI) e fala a resposta em voz alta**.

## ✨ Funcionalidades
- 🎤 Reconhecimento de voz em português (Google Speech Recognition)
- 🤖 Respostas geradas pela API da OpenAI (modelo configurável, padrão `gpt-4o-mini`)
- 🔊 Resposta falada com **edge-tts** (vozes neurais pt-BR) e reprodução multiplataforma — sem `playsound`
- 🧠 Memória da conversa (com limite configurável para controlar custo)
- 📝 Log com data/hora no console e no arquivo `chatbot.log`
- 🛡️ Tratamento de erros: sem internet, fala não entendida ou falha da API não derrubam o programa
- 🔐 Chave da API em arquivo `.env` (nunca no código)

> **Por que não `playsound`?** A versão `1.2.2` depende de GStreamer no Linux e falha com
> `OSError: no library called "gstreamer-1.0" was found`. A reprodução agora usa `pygame`
> e, se ele não estiver disponível, players nativos (`paplay`, `aplay`, `ffplay`, `afplay`,
> `xdg-open`). A voz é gerada com `edge-tts`; se ele faltar, há fallback para `gTTS`.

## 🛠️ Tecnologias
Python 3.10+ · OpenAI API · SpeechRecognition · PyAudio · edge-tts · pygame · python-dotenv

## 🔄 Como funciona
```
Microfone → SpeechRecognition (texto) → OpenAI (resposta) → edge-tts (áudio) → pygame/player nativo → Alto-falante
```

## 🚀 Instalação
```bash
git clone https://github.com/felipe1989tech/voice-ai-chatbot.git
cd voice-ai-chatbot
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
```
> No Linux, o PyAudio pode exigir `sudo apt install portaudio19-dev` antes do `pip install`.
> Para a reprodução sem `pygame`, instale `ffmpeg` ou `pulseaudio-utils` no sistema.

## ⚙️ Configuração
Copie `.env.example` para `.env` e coloque sua chave:
```env
OPENAI_API_KEY=sua_chave_aqui
```
Opcionais: `OPENAI_MODEL`, `SPEECH_LANGUAGE`, `VOICE_LANGUAGE`, `VOICE_NAME`, `VOICE_RATE`, `MAX_HISTORY`, `LOG_FILE`.

- `VOICE_NAME`: voz do edge-tts (padrão `pt-BR-FranciscaNeural`; use `pt-BR-AntonioNeural` para voz masculina).
- `VOICE_RATE`: velocidade da fala, ex.: `+10%`.

## ▶️ Uso
```bash
python main.py
```
Fale após aparecer **"Ouvindo..."**. Diga **"sair"** para encerrar.

## 📄 Licença
MIT — veja [LICENSE](LICENSE).

---

## 🇺🇸 English

A Python voice assistant that **listens through the microphone, transcribes speech, answers with AI (OpenAI) and speaks the reply out loud**.

### Features
- 🎤 Speech recognition (Google Speech Recognition, Portuguese by default)
- 🤖 AI answers via the OpenAI API (configurable model, default `gpt-4o-mini`)
- 🔊 Neural spoken replies with **edge-tts** and cross-platform playback (no `playsound`)
- 🧠 Conversation memory with a configurable limit
- 📝 Timestamped logs in the console and in `chatbot.log`
- 🛡️ Error handling for network, recognition and API failures
- 🔐 API key loaded from a `.env` file

> The old `playsound==1.2.2` required GStreamer on Linux and crashed with
> `OSError: no library called "gstreamer-1.0" was found`. Playback now uses `pygame`
> with native system players as fallback, and speech is generated with `edge-tts`.

### Setup
```bash
git clone https://github.com/felipe1989tech/voice-ai-chatbot.git
cd voice-ai-chatbot
pip install -r requirements.txt
cp .env.example .env   # then set OPENAI_API_KEY
python main.py
```
On Linux, PyAudio may require `sudo apt install portaudio19-dev` first.

### Configuration
Optional: `OPENAI_MODEL`, `SPEECH_LANGUAGE`, `VOICE_LANGUAGE`, `VOICE_NAME`, `VOICE_RATE`, `MAX_HISTORY`, `LOG_FILE`.
`VOICE_NAME` selects the edge-tts voice (default `pt-BR-FranciscaNeural`);
`VOICE_RATE` controls speed (e.g. `+10%`).

### License
MIT — see [LICENSE](LICENSE).

---
Desenvolvido por **Felipe Pinheiro** — ByteCerto
