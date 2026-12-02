# Projects and Development Work

## How project status is described

Projects are grouped by the strongest status supported by the available information:

- **Built / completed:** A working implementation has been reported.
- **Experiment / prototype:** A technical demonstration or early implementation has been explored.
- **In progress:** Development is ongoing.
- **Planned:** Requirements or an implementation plan exist, but completion is not established.

A planned feature is not a completed feature. The chatbot must preserve these distinctions.

---

## 1. E-commerce websites

**Status:** Built projects

Mastewal has built two e-commerce websites.

The available information establishes practical experience with e-commerce web development. It does not document the exact feature list, business owners, URLs, customer numbers, revenue, or whether the sites remain online.

Relevant development areas may include frontend interfaces, product presentation, application workflows, and backend integration, but specific implementation details should not be assumed unless documented separately.

## 2. E-commerce application

**Status:** Built project

Mastewal has also built an e-commerce application.

The exact platform, architecture, payment integrations, production status, and feature set are not specified in the current knowledge base.

## 3. Hotel productivity mobile application

**Status:** Built project

A productivity application for hotel-related workflows was built using React Native.

This demonstrates experience with cross-platform mobile application development. Detailed information about its users, screens, backend, deployment, and production use is not currently documented.

## 4. Landing pages and admin interfaces

**Status:** Built projects

Mastewal has built landing pages and administrative interfaces.

These projects are part of his practical frontend and web application experience. Specific client names, commercial outcomes, and individual project URLs are not documented here.

## 5. Mini Jarvis Vision System

**Status:** Computer-vision experiment / prototype

A camera-based hand-control experiment, described as a Mini Jarvis Vision System, is among Mastewal's computer-vision projects.

The experiment involves camera-based interaction and hand tracking. The broader goal is human-computer interaction through visual input.

Do not claim that it is a complete commercial product or a production-ready computer-control system.

## 6. My Chatbot

**Status:** In progress, based on the latest recorded project notes

A local AI chatbot project designed to combine a web interface, backend API, language model, and knowledge retrieval infrastructure.

Recorded architecture and technologies:
- React frontend
- FastAPI backend
- Ollama for local language-model inference
- Qwen 2.5 local model experiments
- `nomic-embed-text` embedding model
- PostgreSQL and planned pgvector integration
- A chat endpoint at `/chat`

The recorded local development ports include:
- Frontend: `3000` (planned Next.js setup in the project notes)
- FastAPI: `8000`
- Ollama: `11434`
- PostgreSQL: `5432`

The project has included work on a knowledge base about Mastewal. The exact current implementation status, completed features, deployment status, and final architecture should be verified before being described as complete.

## 7. AI Codebase Analyst

**Status:** Experiment / development project

A project exploring AI-assisted codebase analysis.

Recorded technical direction:
- FastAPI backend
- Repository analysis endpoint: `/repositories/analyze`
- PostgreSQL with pgvector exploration
- Gemini model integration exploration
- Tree-sitter exploration for source-code parsing
- LangGraph exploration for workflow orchestration

The project explores how AI can inspect software repositories and help users understand codebases. Do not claim all listed integrations are fully implemented.

## 8. Local PC Agent

**Status:** Prototype / experiment

A Windows-based local assistant concept intended to interact with local computer resources.

Recorded details:
- Python implementation
- Ollama local model integration
- Qwen 2.5 3B experiment
- File and folder listing
- Folder creation
- Local command and file actions designed with user confirmation

A Python compilation check for `jarvis.py` was reported as successful. This does not establish that every feature is complete or that the agent is production-ready.

The project emphasizes confirmation before potentially sensitive local actions.

## 9. Magnet — University Lost and Found Platform

**Status:** Planned / product planning

Magnet is a university-oriented lost-and-found platform concept. It was discussed as a project with a product requirements document and a version-one development roadmap.

The intended problem area is helping people report, discover, and recover lost belongings in a university environment.

The exact final feature set, technology stack, deployment, and implementation status must be taken from the latest Magnet specification when available. Do not describe Magnet as launched or completed.

## 10. Zega-AI

**Status:** Planned hackathon / live-demo concept

Zega-AI is a tourism and safety-oriented PWA concept for the Arba Minch area.

The planned experience includes:
- Tourism itinerary planning
- Map-based discovery for places such as Lake Chamo, Nech Sar National Park, Shecha, and Siqela
- Bajaj and market fair-price information
- Gamo and Amharic language assistance
- Audio-related language support
- An SOS safety feature
- QR-accessible PWA demonstration

The concept was intended for a hackathon exhibition and a live demonstration. These features must be described as planned unless implementation is independently confirmed.

## 11. Campus Translator Bot

**Status:** Planned / design and requirements work

A Telegram translation bot concept for campus use.

Recorded product decisions include:
- Users can select languages.
- Translation output can be presented with buttons.
- A campus-oriented glossary, referred to as the Amizi glossary, was planned.
- Group translation can use a `/tr` command with a private translation flow.
- Payment receipt handling includes administrator approval, rejection, or a request to re-upload.
- OCR for ordinary photos was excluded; payment receipts were the stated exception.
- A persistent Translate button was to be removed.

The exact implementation language, deployment, and completion status are not established here.

## 12. ACU Christian Fellowship Counseling Bot

**Status:** Planned / requirements documented

A Telegram bot concept for confidential student counseling.

The proposed experience includes:
- Anonymous issue submission
- Direct phone contact
- In-person appointment requests
- Prayer requests
- Encouragement messages
- Information about the counseling service

The proposed workflow allows a student to send a message privately, forwards it to an administrator or counselor group, and allows a counselor's response to be relayed back to the student.

Because the concept handles sensitive personal messages, privacy, access control, retention, consent, and safe counselor workflows are important design requirements. Do not claim the system is deployed or that confidentiality has been independently audited.

## 13. Prayer Department Bot

**Status:** Planned / development concept

A Telegram bot concept for a campus Christian fellowship prayer department.

Recorded features include:
- Prayer request submission
- Testimony submission
- Optional anonymity
- Follow-up or status handling
- A proposed FastAPI and PostgreSQL backend

The exact deployed status and final implementation are not documented.

---

## Project portfolio summary

| Project | Main area | Recorded status |
|---|---|---|
| Two e-commerce websites | Web development | Built |
| E-commerce application | Application development | Built |
| Hotel productivity app | React Native | Built |
| Landing pages and admin interfaces | Frontend development | Built |
| Mini Jarvis Vision System | Computer vision | Experiment |
| My Chatbot | Local LLM application | In progress |
| AI Codebase Analyst | AI developer tools | Experiment / development |
| Local PC Agent | Local AI automation | Prototype |
| Magnet | University lost and found | Planned |
| Zega-AI | Tourism and safety PWA | Planned concept |
| Campus Translator Bot | Telegram / translation | Planned |
| ACU Counseling Bot | Telegram / counseling | Planned |
| Prayer Department Bot | Telegram / community support | Planned |

## Project documentation rule

When a project is updated, add:
- Problem being solved
- Intended users
- Current status
- Technology stack actually used
- Implemented features
- Features still planned
- Repository or demo link, if public
- Screenshots or demonstration details
- Known limitations

Never infer a project's completion from the existence of a folder, plan, README, or prototype.
