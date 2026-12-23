**# Xeno AI – System Architecture**



**## Voice Processing Pipeline**



**```mermaid**

**flowchart TD**

&#x20;   **A\[User Voice Input] --> B\[Wake Word Detection - Vosk]**

&#x20;   **B --> C\[Speech Recognition - Whisper]**

&#x20;   **C --> D\[AI Conversation - Ollama]**

&#x20;   **D --> E\[Local LLM - Xeno]**

&#x20;   **E --> F\[Response Generation]**

&#x20;   **F --> G\[Text-to-Speech - Piper]**

&#x20;   **G --> H\[Voice Output]**



&#x20;   **D <--> I\[SQLite Conversational Memory]**



&#x20;   **C --> J\[Windows Automation]**

&#x20;   **J --> K\[Application and System Control]**

**```**



**## Components**



**| Component | Technology | Responsibility |**

**|---|---|---|**

**| Wake Word | Vosk | Detect assistant activation phrase |**

**| Speech Recognition | Whisper | Convert user speech to text |**

**| AI Engine | Ollama | Run local language model |**

**| Memory | SQLite | Store conversation history |**

**| Speech Output | Piper | Generate spoken responses |**

**| Automation | Python | Control selected Windows functions |**



**## Design Approach**



**Xeno uses a modular architecture where voice input, AI processing, memory, speech output, and system automation operate as separate components.**



**The design aims to support local processing, extensibility, and personalized desktop interaction.**

