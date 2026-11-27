# DocuMind AI — Multi-Format Document Summarizer & Q&A Assistant

**Live Demo:** [https://documind-ai-kg1h.onrender.com](https://documind-ai-kg1h.onrender.com)

An AI-powered web application built with **FastAPI**, **Groq LLM API**, and **Tailwind CSS** that extracts text from **PDF, DOCX, and TXT** documents to generate instant structured summaries, extract key metrics, and answer follow-up questions in real time.

## Key Features
- **Multi-Format Support:** Parses and extracts text from `.pdf`, `.docx`, and `.txt` files seamlessly.
- **Interactive Follow-up Q&A:** Maintains session chat history on the frontend to ask multiple questions about an uploaded document.
- **Quick Action Prompts:** One-click extraction for bullet summaries, key numbers/dates, and regional language (Telugu) summaries.
- **Containerized Cloud Deployment:** Dockerized and deployed on Render with environment-based secret management.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **AI / LLM:** Groq API (Dynamic active model selection & rate-limit token chunking)
- **Document Parsing:** `pypdf`, `python-docx`
- **Frontend:** HTML5, Tailwind CSS, Marked.js
- **DevOps & Cloud:** Docker, Render, GitHub

## Local Setup
1. Clone the repository:
   ```bash
   git clone [https://github.com/shivakrishna974/DocuMind-AI.git](https://github.com/shivakrishna974/DocuMind-AI.git)
   cd DocuMind-AI
