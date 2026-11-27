import os
import io
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from pypdf import PdfReader
from docx import Document
from groq import Groq

# secrets.env ఫైల్ నుండి API Key లోడ్ చేయడం
load_dotenv("secrets.env")

app = FastAPI(title="DocuMind AI — Multi-Format Document Assistant")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)


def extract_text_from_file(filename: str, file_bytes: bytes) -> str:
    ext = filename.lower().split(".")[-1]
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(file_bytes))
        return "\n".join([page.extract_text() or "" for page in reader.pages])
    elif ext == "docx":
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs])
    elif ext == "txt":
        return file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Unsupported file format. Please upload PDF, DOCX, or TXT.")


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>DocuMind AI — Smart Document Summarizer & Q&A</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
        <style>
            .markdown-body ul { list-style-type: disc; margin-left: 1.5rem; margin-top: 0.5rem; margin-bottom: 0.5rem; }
            .markdown-body ol { list-style-type: decimal; margin-left: 1.5rem; margin-top: 0.5rem; margin-bottom: 0.5rem; }
            .markdown-body strong { color: #0f172a; font-weight: 700; }
            .markdown-body p { margin-bottom: 0.6rem; }
        </style>
    </head>
    <body class="bg-gradient-to-br from-slate-100 via-blue-50 to-indigo-50 min-h-screen text-slate-800 font-sans">
        <div class="max-w-4xl mx-auto py-10 px-4">
            <div class="text-center mb-8">
                <span class="inline-block bg-blue-100 text-blue-700 text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider mb-2">
                    FastAPI • Groq LLM • Multi-Format AI
                </span>
                <h1 class="text-3xl md:text-4xl font-extrabold text-slate-900 tracking-tight">DocuMind AI</h1>
                <p class="text-slate-600 mt-2 text-sm md:text-base">
                    Upload <b>PDF, DOCX, or TXT</b> files to summarize and chat with your documents in real time.
                </p>
            </div>

            <div class="bg-white rounded-2xl shadow-xl border border-slate-200/80 overflow-hidden p-6 md:p-8">
                <form id="docForm" class="space-y-6">
                    <div>
                        <label class="block text-sm font-semibold text-slate-700 mb-2">1. Upload Document (PDF, DOCX, TXT)</label>
                        <div id="dropZone" class="border-2 border-dashed border-slate-300 hover:border-blue-500 rounded-xl p-6 text-center transition cursor-pointer bg-slate-50/50 hover:bg-blue-50/30">
                            <input type="file" id="fileInput" name="file" accept=".pdf,.docx,.txt" required class="hidden">
                            <svg class="w-10 h-10 text-blue-500 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path>
                            </svg>
                            <p id="fileNameDisplay" class="text-sm font-medium text-slate-700">Click to choose a file or drag & drop here</p>
                            <p class="text-xs text-slate-400 mt-1">Supports .pdf, .docx, and .txt files</p>
                        </div>
                    </div>

                    <div>
                        <label class="block text-sm font-semibold text-slate-700 mb-2">2. Ask a Question or Select Quick Action</label>
                        <input type="text" id="questionInput" name="question"
                            placeholder="Leave blank for an automatic summary, or ask a specific question..."
                            class="w-full px-4 py-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 outline-none transition text-sm">

                        <div class="flex flex-wrap gap-2 mt-3">
                            <button type="button" onclick="setPrompt('Summarize this document in clear bullet points.')"
                                class="text-xs bg-slate-100 hover:bg-blue-100 text-slate-700 hover:text-blue-700 font-medium px-3 py-1.5 rounded-lg transition">
                                ✨ Bullet Summary
                            </button>
                            <button type="button" onclick="setPrompt('Extract all key dates, amounts, names, and important figures.')"
                                class="text-xs bg-slate-100 hover:bg-blue-100 text-slate-700 hover:text-blue-700 font-medium px-3 py-1.5 rounded-lg transition">
                                📊 Key Data & Numbers
                            </button>
                            <button type="button" onclick="setPrompt('ఈ డాక్యుమెంట్ సారాంశాన్ని తెలుగులో ముఖ్య పాయింట్ల రూపంలో వివరించండి.')"
                                class="text-xs bg-slate-100 hover:bg-blue-100 text-slate-700 hover:text-blue-700 font-medium px-3 py-1.5 rounded-lg transition">
                                🇮🇳 తెలుగులో సారాంశం
                            </button>
                        </div>
                    </div>

                    <button type="submit" id="submitBtn"
                        class="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3.5 px-6 rounded-xl shadow-md transition">
                        Analyze Document
                    </button>
                </form>

                <div id="loading" class="hidden mt-8 py-6 text-center border-t border-slate-100">
                    <div class="inline-block animate-spin rounded-full h-9 w-9 border-4 border-blue-600 border-t-transparent"></div>
                    <p class="mt-3 text-sm text-slate-600 font-medium">Processing document with AI...</p>
                </div>

                <div id="chatContainer" class="hidden mt-8 pt-6 border-t border-slate-200 space-y-4">
                    <div class="flex justify-between items-center">
                        <span id="metaInfo" class="text-xs font-semibold text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full"></span>
                        <button onclick="clearChat()" class="text-xs text-slate-500 hover:text-red-600 font-medium">Clear History</button>
                    </div>
                    <div id="chatHistory" class="space-y-4 max-h-[500px] overflow-y-auto pr-1"></div>
                </div>
            </div>
        </div>

        <script>
            const dropZone = document.getElementById('dropZone');
            const fileInput = document.getElementById('fileInput');
            const fileNameDisplay = document.getElementById('fileNameDisplay');
            const questionInput = document.getElementById('questionInput');
            const chatHistory = document.getElementById('chatHistory');
            const chatContainer = document.getElementById('chatContainer');

            dropZone.addEventListener('click', () => fileInput.click());
            fileInput.addEventListener('change', () => {
                if (fileInput.files.length > 0) {
                    fileNameDisplay.innerHTML = `<span class="text-blue-600 font-bold">Selected:</span> ${fileInput.files[0].name}`;
                }
            });

            dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('border-blue-500', 'bg-blue-50'); });
            dropZone.addEventListener('dragleave', () => { dropZone.classList.remove('border-blue-500', 'bg-blue-50'); });
            dropZone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropZone.classList.remove('border-blue-500', 'bg-blue-50');
                if (e.dataTransfer.files.length > 0) {
                    fileInput.files = e.dataTransfer.files;
                    fileNameDisplay.innerHTML = `<span class="text-blue-600 font-bold">Selected:</span> ${e.dataTransfer.files[0].name}`;
                }
            });

            function setPrompt(text) { questionInput.value = text; }
            function clearChat() { chatHistory.innerHTML = ''; chatContainer.classList.add('hidden'); }

            document.getElementById('docForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                if (!fileInput.files.length) { alert("Please select a file first."); return; }

                const loading = document.getElementById('loading');
                const submitBtn = document.getElementById('submitBtn');
                const userQuestion = questionInput.value.trim() || "Document Summary";

                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                formData.append('question', questionInput.value);

                loading.classList.remove('hidden');
                submitBtn.disabled = true;
                submitBtn.classList.add('opacity-60');

                try {
                    const res = await fetch('/analyze', { method: 'POST', body: formData });
                    const data = await res.json();
                    loading.classList.add('hidden');
                    chatContainer.classList.remove('hidden');

                    const entry = document.createElement('div');
                    entry.className = "bg-slate-50 p-5 rounded-xl border border-slate-200 space-y-2";

                    if (data.error) {
                        entry.innerHTML = `<p class="text-red-600 font-semibold text-sm">${data.error}</p>`;
                    } else {
                        document.getElementById('metaInfo').innerText = `Active File: ${data.filename} • Model: ${data.model_used}`;
                        entry.innerHTML = `
                            <div class="text-xs font-bold text-blue-700 bg-blue-50 inline-block px-2.5 py-1 rounded-md">Q: ${userQuestion}</div>
                            <div class="markdown-body text-slate-800 text-sm md:text-base leading-relaxed pt-1">${marked.parse(data.answer)}</div>
                        `;
                    }
                    chatHistory.prepend(entry);
                    questionInput.value = '';
                } catch (err) {
                    loading.classList.add('hidden');
                    alert("Server connection failed.");
                } finally {
                    submitBtn.disabled = false;
                    submitBtn.classList.remove('opacity-60');
                }
            });
        </script>
    </body>
    </html>
    """


@app.post("/analyze")
async def analyze_document(file: UploadFile = File(...), question: str = Form("")):
    try:
        if not GROQ_API_KEY:
            return {"error": "GROQ_API_KEY is missing. Please set it in your secrets.env file or environment variables."}

        file_bytes = await file.read()
        extracted_text = extract_text_from_file(file.filename, file_bytes)
        if not extracted_text.strip():
            return {
                "error": "ఈ ఫైల్‌లో టెక్స్ట్ కనుగొనబడలేదు. దయచేసి టెక్స్ట్ ఉన్న PDF, DOCX, లేదా TXT ఫైల్ అప్‌లోడ్ చేయండి."}

        user_task = question if question.strip() else "Provide a clear, well-structured summary of this document using bullet points."
        prompt = f"Document Content:\n{extracted_text[:15000]}\n\nTask: {user_task}"

        models_list = [m.id for m in client.models.list().data if "whisper" not in m.id and "guard" not in m.id]
        active_model = next(
            (m for m in models_list if "llama-3.1-8b" in m or "gpt-oss" in m or "llama" in m),
            models_list[0]
        )
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model=active_model,
        )

        return {
            "filename": file.filename,
            "model_used": active_model,
            "answer": chat_completion.choices[0].message.content
        }
    except Exception as e:
        return {"error": str(e)}