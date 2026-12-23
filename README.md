# Xeno AI – Personal AI Voice Assistant

A Python-based personal AI voice assistant that combines local AI inference, voice interaction, conversational memory, and Windows desktop automation.

Xeno is designed to provide a personalized assistant experience using locally running AI models and modular Python components.

## Overview

Xeno allows users to interact with an AI assistant through voice and natural language. It integrates speech recognition, wake-word detection, a local language model, text-to-speech, persistent conversational memory, and desktop automation.

The project explores how multiple AI and automation technologies can work together to create a practical personal assistant.

## Key Features

- **Voice Interaction:** Communicate with the assistant using spoken commands.
- **Wake-Word Detection:** Activate the assistant using a predefined wake phrase.
- **Speech Recognition:** Convert spoken input into text using Whisper.
- **Local AI Inference:** Generate conversational responses using Ollama and a locally running language model.
- **Text-to-Speech:** Convert AI responses into speech using Piper.
- **Conversational Memory:** Store conversation history locally using SQLite.
- **Windows Automation:** Perform selected desktop and application control tasks.
- **Modular Architecture:** Separate components for voice processing, AI interaction, memory, and system control.

## System Architecture

```text
        User Voice Input
               |
               v
       Wake-Word Detection
               |
               v
        Speech Recognition
            (Whisper)
               |
               v
        AI Conversation
      (Ollama + Local LLM)
               |
         +-----+-----+
         |           |
         v           v
   SQLite Memory   Windows
                  Automation
         |
         v
      AI Response
         |
         v
      Piper TTS
         |
         v
     Voice Output
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Ollama | Local language model execution |
| Whisper | Speech recognition |
| Vosk | Wake-word detection |
| Piper TTS | Speech synthesis |
| SQLite | Local conversational memory |
| Windows Automation | Desktop and system interaction |

## Project Structure

```text
Xeno-AI/
│
├── snowpie.py
├── snowpie_voice.py
├── wake_test.py
├── windows_control.py
├── Modelfile
├── requirements.txt
├── README.md
└── .gitignore
```

## Privacy

Xeno is designed around local AI processing and local conversational memory.

Conversation history is stored locally using SQLite. Voice models and personal memory files are excluded from the public GitHub repository.

The assistant runs on the user's own computer, with local AI inference provided through Ollama.

## Project Goals

- Develop a practical personal AI assistant.
- Integrate speech recognition with conversational AI.
- Explore local language model deployment.
- Implement persistent conversational memory.
- Enable useful desktop automation.
- Improve the reliability of natural voice interaction.

## Future Development

- Improve speech recognition accuracy.
- Enhance contextual memory and retrieval.
- Expand desktop automation capabilities.
- Improve task execution and command handling.
- Develop a more robust assistant architecture.

## Project Status

Personal AI assistant under active development.

## Developer

**Adithya Gudipati**

GitHub: [Adithya216](https://github.com/Adithya216)

Project Repository: [Xeno-AI](https://github.com/Adithya216/Xeno-AI)