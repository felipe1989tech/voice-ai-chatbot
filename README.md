# 🎙️ Voice AI Chatbot

**🇧🇷 Português** | [🇺🇸 English](#-english)

Assistente de voz em Python que **ouve pelo microfone, entende a fala, responde com inteligência artificial (OpenAI) e fala a resposta em voz alta**.

## ✨ Funcionalidades
- 🎤 Reconhecimento de voz em português (Google Speech Recognition)
- 🤖 Respostas geradas pela API da OpenAI (modelo configurável, padrão `gpt-4o-mini`)
- 🔊 Resposta falada com gTTS
- 🧠 Memória da conversa (com limite configurável para controlar custo)
- 📝 Log com data/hora no console e no arquivo `chatbot.log`
- 🛡️ Tratamento de erros: sem internet, fala não entendida ou falha da API não derrubam o programa
- 🔐 Chave da API em arquivo `.env` (nunca no código)

## 🛠️ Tecnologias
Python 3.10+ · OpenAI API · SpeechRecognition · PyAudio · gTTS · playsound · python-dotenv

## 🔄 Como funciona
```
Microfone → SpeechRecognition (texto) → OpenAI (resposta) → gTTS (áudio) → Alto-falante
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

## ⚙️ Configuração
Copie `.env.example` para `.env` e coloque sua chave:
```env
OPENAI_API_KEY=sua_chave_aqui
```
Opcionais: `OPENAI_MODEL`, `SPEECH_LANGUAGE`, `VOICE_LANGUAGE`, `MAX_HISTORY`, `LOG_FILE`.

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
- 🔊 Spoken replies with gTTS
- 🧠 Conversation memory with a configurable limit
- 📝 Timestamped logs in the console and in `chatbot.log`
- 🛡️ Error handling for network, recognition and API failures
- 🔐 API key loaded from a `.env` file

### Setup
```bash
git clone https://github.com/felipe1989tech/voice-ai-chatbot.git
cd voice-ai-chatbot
pip install -r requirements.txt
cp .env.example .env   # then set OPENAI_API_KEY
python main.py
```
Say **"sair"** ("exit") to quit.

### License
MIT — see [LICENSE](LICENSE).

---
Desenvolvido por **Felipe Pinheiro** — ByteCerto
