# LocAI

[Türkçe](README.md) · [Release notes](https://github.com/EnesKaleci/LocAI/releases/tag/v2.3.1)

I built LocAI because I wanted an assistant I could talk to in Turkish even when my internet connection dropped. It runs on a Windows PC and opens in a browser. You can ask about a PDF, talk through a bug in your code or set a reminder without signing up for a service or paying for API calls.

## [Download LocAI for Windows](https://github.com/EnesKaleci/LocAI/releases/download/v2.3.1/LocAI-Kur.exe)

Open **LocAI-Kur.exe** and click **Kurulumu başlat** to begin. The installer and app are in Turkish. The first download includes the models, so allow some time. If the connection drops, click **Tekrar dene** to resume.

- The download is about **20.42 GB**. Allow **55 GB** of free space while setup unpacks the files.
- For reference, my PC runs Windows 11 with 16 GB of RAM and an RTX 3060 Ti with 8 GB of VRAM. The package requires an NVIDIA driver compatible with CUDA 13.5.
- If you used the 2.3.0 installer, stop the app with **LocAI Kapat** first. This update reuses your models. The installer is unsigned and hasn't been tested end to end. Windows may display a warning.

Use the **LocAI** desktop shortcut to start the app and **LocAI Kapat** to stop it. Closing the tab leaves the local server running. After 15 idle minutes, it unloads the model to free up memory. Your next message loads it again.

Installing on a computer without internet access? [Prepare the packages on a USB drive](docs/M20.md).

## Math in chat

Use $x^2$ for inline math or $$x^2$$ for display math. Formulas render offline on desktop and phone.

## A few things to try

**Compare two quotes.** Add both PDFs to **Bilgi tabanı**, select them and open **Seçili belgeleri araştır**. Ask how delivery dates and warranty terms differ. Expand the numbered excerpts to check the answer against the original wording. LocAI works with selected passages and can miss details.

**Have a conversation in Turkish.** Turn on the microphone and pause when you finish speaking. LocAI sends the question, reads the answer aloud if enabled, then listens again. Press Esc to stop.

**Trace a bug across files.** Put a copy of your project in the workspace. Open **Yazılım asistanı**, select the relevant files and ask what happens if a function receives an empty list. Review the diff before you save. Windows asks for confirmation before LocAI writes the change. [Workspace limits and revision history](docs/M23.md)

## Where to find things

- [Calendar and memory](docs/M21.md) covers recurring tasks and writing preferences for individual projects. Leave the tab open for reminders.
- [Document research](docs/M22.md) explains how to compare sources and export a Word or PDF report.
- [Image studio](docs/M16.md) covers generation and editing. Use [image analysis](docs/M12.md) for screenshots and photos.
- [Phone pairing](docs/M17.md) lets you chat over your local network. Phone conversations stay separate from desktop chats.
- [Control center](docs/M19.md) shows the current model and memory usage. Press **Ctrl + Shift + L** to open it.

## What stays on the PC

Windows protects chats and notes in `memory/locai.sqlite3` using your Windows account. Workspace files and exported reports are outside that protection. Read the [backup and restore guide](docs/M18.md) before moving to another computer.

The local API has no password. Keep ports 8000 and 8080 on loopback. Use the built-in pairing screen for phone access.

## Clone and run

~~~powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\LocAI.cmd
~~~

The launcher downloads missing packages on first use. To update a Git installation, stop LocAI, run `git pull --ff-only` in the project folder and start it again.

## Development

Clone the repository and use Python 3.13, Node.js and npm on Windows. Run the setup script before creating the virtual environment. The developer launcher uses the virtual environment. Dependencies may require internet on first install.

```powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\tools\Setup-LocAI.ps1
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
npm ci --prefix frontend
.\.venv\Scripts\python.exe -m unittest tests.test_routing tests.test_storage tests.test_lifecycle
.\LocAI.cmd
```

| Path | Responsibility |
|---|---|
| backend/ | FastAPI chat, streaming, voice and desktop endpoints |
| core/routing.py | Turkish intent rules and manual override |
| core/lifecycle.py | Local llama.cpp process, switching and idle timer |
| core/model.py | Prompt budget, local generation and streamed output |
| core/store.py, core/knowledge.py | SQLite turns, notes and document retrieval |
| frontend/public/ | Local HTML, CSS, JavaScript, icons and audio capture |
| tools/, tests/ | Packaging, diagnostics, unit and integration tests |

With a fresh test instance running, try the API from a second PowerShell window. The example saves a chat locally.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/models"
$body = @{ message = 'Python ile listeyi ters cevir'; model = 'auto' } | ConvertTo-Json
Invoke-RestMethod "$base/chat" -Method Post -ContentType 'application/json' -Body $body
```

POST /chat and /chat/stream accept model values auto, general, code or reason. Reuse session_id to continue. The streaming endpoint emits newline-delimited JSON. GET /health reports readiness. POST /voice/speak accepts text and engine (piper or tolga) and returns WAV audio. See [contribution guidelines](CONTRIBUTING.md) for testing.

## Components and terms

The [MIT license](LICENSE) applies to original LocAI code. Bundled assets, models, libraries and runtimes retain their own terms. Review [third-party notices](THIRD_PARTY.md), especially the non-commercial DFKI training data conditions, before redistribution or commercial use.
