# About Me chatbot

Chatbot personal diseñado para responder preguntas sobre mi trayectoria profesional, utilizando como base el contenido del archivo `information/INFO.md`. Ideal para reclutadores que buscan una visión rápida, estructurada y consistente de mi experiencia.

## Tecnologías

El proyecto combina varias piezas de la pila LangChain para ofrecer respuestas contextualizadas sobre mi trayectoria:

- `LangChain`, `LangChain Core` y los `LangChain Text Splitters` para construir la cadena que procesa las preguntas y divide el Markdown en secciones manejables.
- `FAISS` como vector store en memoria que permite recuperar con rapidez los fragmentos mas relevantes del archivo INFO.md.
- `OpenAI GPT-3.5 Turbo` para generar las respuestas controladas por el prompt de sistema.
- `LangServe`, `FastAPI` y `Uvicorn` para exponer la cadena como servicio HTTP y permitir el acceso desde el cliente CLI o el playground.

## Arquitectura

El flujo es sencillo: el cliente CLI o el playground de LangServe envian la pregunta al servicio FastAPI, este invoca la cadena de LangChain que consulta a FAISS, construye el prompt con el contexto recuperado y finalmente devuelve la respuesta al usuario.

```mermaid
flowchart LR
    U[Usuario] -->|Pregunta| C[Cliente CLI o Playground]
    C -->|HTTP| API[FastAPI + LangServe]
    API --> CH[Cadena LangChain<br/>+ historial]
    CH -->|Embeddings| VS[(FAISS)]
    VS --> CH
    CH -->|Respuesta| API
    API -->|Mensaje| U
```

## Instalación

Clona el repositorio del proyecto aboutme-chatbot:
```bash
git clone https://github.com/tadeograch/aboutme-chatbot.git
```
Cambia al directorio del proyecto:
```bash
cd aboutme-chatbot
```
Instala los requisitos:
```bash
pip install -r requirements.txt
```
No olvides de agregar la variable de entorno OPENAI_API_KEY con el valor de tu api key.

## Cómo usarlo

Levanta el servicio localmente con Uvicorn:
```bash
uvicorn service:app --reload --port 8000
```
Para hacer preguntas, ejecuta el cliente CLI con tu consulta, por ejemplo:
```bash
python client.py "¿Cuáles son sus motivaciones?"
```
También puedes interactuar con el LangServe Playground desde tu navegador:
```bash
http://localhost:8000/aboutme_chatbot/playground
```

## Adicional

### [Tadeo Grach Portfolio](https://tadeograch.com)

Disponible también directamente desde mi sitio web, para quienes prefieren la versión “todo en uno”.

## Autores

Tadeo Grach
