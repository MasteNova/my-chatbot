# Knowledge Base — Ask Mastewal

This folder contains the public information that the **Ask Mastewal** chatbot is
allowed to use when answering questions about Mastewal Molachew.

It is both a real project artifact and a learning project: the chatbot uses this
knowledge base as the input to a Retrieval-Augmented Generation (RAG) pipeline.

---

## What this knowledge base is

A small, hand-written collection of Markdown files describing Mastewal's
background, skills, projects, education, services, goals, and answers to common
questions.

It is intentionally:

- **Public** — nothing private or sensitive belongs here.
- **Factual** — files describe; they do not sell.
- **Accurate** — completed work is marked as completed; in-progress and learning
  areas are marked as such.
- **Complete enough to answer real questions**, but small enough to read by hand.

---

## What Ask Mastewal is

**Ask Mastewal** is an AI-powered portfolio assistant.

A visitor opens Mastewal's portfolio, sees a chat interface, and can ask anything
about him — his skills, projects, experience, education, services, and goals. The
chatbot answers using only the information in this folder.

If the answer is not in this folder, the chatbot says so instead of guessing.

---

## File structure

```text
knowledge/
├── README.md       ← you are here
├── about.md        ← who Mastewal is
├── skills.md       ← technologies and skill areas, grouped by level
├── projects.md     ← projects built or in progress, with status
├── education.md    ← formal education, self-directed learning, languages
├── services.md     ← what Mastewal can be hired to help with
├── goals.md        ← short-term and long-term goals
└── faq.md          ← short answers to common questions (includes contact info)