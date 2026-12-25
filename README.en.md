# LocAI · v2.3.0

**[Türkçe](README.md)** · [Windows release](https://github.com/EnesKaleci/LocAI/releases/tag/v2.3.0) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)

## [Download LocAI for Windows ↗](https://github.com/EnesKaleci/LocAI/releases/download/v2.3.0/LocAI-Kur.exe)

Open **LocAI-Kur.exe**, click **Kurulumu başlat** to install and **LocAI’ı aç** to launch. Use **LocAI** and **LocAI Kapat** on your desktop to start and stop the app. No Git or Python installation is needed.

Designed for Windows x64 with a compatible NVIDIA GPU. Allow 55 GB free space. First setup downloads about 20.42 GB. Click **Tekrar dene** to resume after an interruption. Runs offline after installation. The Turkish installer is unsigned and has not been tested end to end.

LocAI is a Turkish-first personal assistant for Windows. Chat, document retrieval, speech recognition and speech synthesis run on your machine. After setup, these features work without an internet connection, API key or subscription. The interface is currently in Turkish.

## Clone and run

On Windows 11 x64 with a compatible NVIDIA driver, run in PowerShell:

~~~powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
.\LocAI.cmd
~~~

The first launch downloads about 20.42 GB from GitHub Releases. Allow 55 GB free during setup. The launcher verifies the pinned SHA-256 manifest and installs models, Python, Node.js and dependencies while keeping the cloned source editable. Run the command again to resume interrupted downloads. Later starts work offline. Use a fresh clone. An existing developer .venv takes precedence.

## Coding assistant · M23

Open **Yazılım asistanı** from the sidebar. Use **Klasörü aç** to find the local workspace. Place a project copy there or use **Yeni klasör** to create a folder. Enter a relative folder name such as MyProject and click **Tara**.

1. Check up to five source files for context. Click a filename to edit it. To start a new file, enter a path such as MyProject/app.py and select **Aç / Yeni**.
2. Choose project analysis, debugging advice, code editing, README or technical documentation. Qwen Coder sees saved content only. **Taslağa aktar** transfers a proposal to the editor.
3. Review **Farkı göster** before saving. The preview is single-use and expires after five minutes. Windows confirmation applies the change to one file. Select an earlier version to preview a restore. Undoing creation removes the file.
4. **Git geçmişi** reads the last 15 commits of the selected local repository using Git for Windows in its default location. Integration is read-only. The assistant does not execute project code or push it to a remote.

[Workspace limits and retention](docs/M23.md) · Released without functional testing.

## Document research · M22

In **Bilgi tabanı**, select one to six documents and click **Seçili belgeleri araştır**.

- **Anlamsal ara** expands a query with related terms using local Qwen, then scores matching word prefixes with greater weight on the original terms. No separate embedding model is downloaded.
- **Kaynaklı yanıt**, **Özetle**, **Karşılaştır** and **Rapor oluştur** produce answers, summaries, comparisons and reports from up to six excerpts. Select at least two documents for comparison. A focus topic is optional for summaries and reports. Inspect the numbered evidence before relying on conclusions. Citation numbers can be wrong and sampling can miss relevant passages.
- **Bilgi grafiği** maps the selected documents using cosine similarity of TF-IDF vectors built from up to 180 frequent terms per document. Edges show shared vocabulary. Scores do not establish accuracy or causation.
- **PDF indir** generates up to 12 image-based pages with Windows Arial. **Word indir** creates an editable DOCX. Graph relationships are exported as text. Downloaded files are unencrypted.

Research excludes personal notes. Documents and inference stay on the computer. No additional installation is required. Released without functional testing.

## Personal assistant · M21

- **Ajanlar ve görevler** saves jobs, completed steps and results in encrypted local storage. Pending jobs resume on startup, repeating an interrupted step. Cancel an active job before deleting its record.
- In **Veri ve planlama → Takvim**, choose priority, recurrence and a 10, 30 or 60 minute reminder. Completing a recurring task advances it to the next occurrence. **Bugünün planı** ranks overdue and high-priority tasks, breaking ties by due time.
- Keep LocAI and its browser tab open for reminders. Desktop notifications are optional. Background tabs may delay alerts. Overdue tasks are shown on reopening.
- In **Kişisel hafıza → Kişisel yanıt ayarları**, set a project-specific writing style. Optional learning infers length, format and example preferences repeated at least twice across the last 80 user messages in that project. Turn learning off to disable these inferences. **Geçmişten hatırla** separately adds short excerpts from up to two relevant question and answer pairs in the same project. Document chats skip this context.

## Agents and offline packages · M20

Open **Ajanlar ve görevler**, enter a goal, select a specialist and press **Sıraya ekle**. Zero starts immediately. Delay a job by up to 24 hours. Planning, drafting, review and revision share the local inference engine sequentially. Expand individual outputs, cancel a job or delete a result. Revoking agent permission cancels queued and running jobs.

Agents produce text only. Chat may be busy during inference. LocAI holds up to five active jobs and twelve entries including results. Closing the panel keeps jobs running. Records persist from v2.1.0 onward.

[Package management and offline installation](docs/M20.md) · Released without functional testing.

## Control center · M19

Open **Kontrol merkezi** in the sidebar, select the pulse icon in the top bar or press **Ctrl + Shift + L**. CPU, RAM, GPU and VRAM charts refresh roughly every three seconds while visible. Free space refers to the LocAI drive. Unavailable NVIDIA readings appear as dashes.

- Check the active model and idle countdown. **Uyut** unloads an idle inference engine. A new message wakes it.
- **Görev akışı** shows chat steps, phone chats and visual operations. Only the type, duration and outcome of the last eight operations are retained in memory for this list. Message text is excluded.
- **Modül izinleri → Yönet** opens permission settings. An enabled permission does not indicate installation or runtime status.

No extra packages, cloud services or paid APIs are required. Released without functional testing.

## Security and backup · M18

**Before upgrading**, stop LocAI and keep a secure copy of the memory directory. At startup the existing SQLite image is protected using Windows DPAPI. The original is replaced only after the encrypted migration snapshot has been decrypted and compared with the original bytes. The filename stays the same. The new format cannot be opened directly by older versions or generic SQLite tools.

Open **Ayarlar → Güvenlik ve yedekleme** to change module permissions with native confirmation, view recent activity or create a manual backup. Permissions apply to new requests. Manage browser device permissions separately. The last 100 activity records contain timestamps, module names and status, without message content or filenames.

The first snapshot each running day is stored in backups/vault. Seven automatic copies are retained. Manual, migration and pre-restore snapshots are kept separately. Use separate physical storage for protection against disk failure.

**Restore** by stopping LocAI, opening LocAI-Geri-Yukle.cmd, selecting a number and typing GERI YUKLE to confirm. The current memory is backed up before replacement. Permissions revert to their backed-up state. Keep the original files if decryption fails.

**Limits** · DPAPI normally requires the same computer and Windows user profile. Reinstalling Windows or losing the profile may make backups unreadable. Same-user processes can access data. SQLite is open in RAM while in use. Legacy backups, workspace files, screenshots, downloads and temporary files are outside this protection. Each write protects the entire image, with increasing RAM and latency costs for large archives. Released without functional testing.

## Phone access · M17

Keep LocAI running on the computer. Use a phone browser on the same trusted private subnet. Ethernet and Wi-Fi can coexist. No internet connection, external account, paid API or phone app is required after installation.

1. On the desktop, open **Telefon**, select your home network IPv4 address and click **Eşleştirmeyi başlat**. Avoid guest networks, VPNs and virtual adapters.
2. Open the displayed HTTPS URL on the phone. Windows creates a temporary self-signed certificate for each session. Compare its SHA-256 fingerprint in the browser with the desktop display. If unavailable or different, do not connect. Never disable browser security controls.
3. Enter the single-use eight-digit code within three minutes. Five failed attempts end pairing.
4. Type or press **Konuş** then **Durdur** to dictate up to 28 seconds. Review the transcript before sending. Use **Sesli oku** to hear replies. Some browsers block local certificates, microphone access or autoplay.
5. Choose **Bağlantıyı kes** to disconnect. Closing the desktop panel alone does not end the session. One phone can connect for an hour. Refreshing the phone page may require pairing again.

Mobile context lasts for up to eight turns in RAM. The phone has no routes for personal notes, projects, desktop history, files, camera, screen or desktop control. Revoking access cannot erase text already shown on the phone.

Disabled by default. Allow only the trusted private network if Windows Firewall prompts. TCP 8443 is for the selected local address and subnet only. Never forward ports or expose 8000 or 8080. Network client isolation may prevent pairing. Published without functional testing.

## Image studio · M16

Select **Görsel stüdyo** in the sidebar. Set the aspect ratio, write a prompt and click **Görsel üret**. English prompts generally work best. Example: *A mountain village at sunrise, watercolor, soft light*. Advanced controls include steps, negative prompt and seed. A seed of −1 selects a random value.

Use **Görsel aç** to import a PNG, JPEG or WebP. Adjust brightness, contrast, saturation, rotation and horizontal mirroring in the browser. To restyle, enter a prompt and click **Tarifle yeniden işle**. The preview is center-cropped to the selected aspect ratio. Lower strength preserves more of the input. Undo returns to the previous frame. Save with **PNG indir** before closing.

Local generation uses Stable Diffusion 1.5 FP16 and stable-diffusion.cpp with Vulkan. A compatible graphics driver is required. The chat model unloads during generation. Temporary prompt and image files are normally removed after processing. Images are not added to chat history. No network or API key is needed after setup. This release was published without functional testing.

Stop LocAI, run git pull --ff-only and launch LocAI.cmd for an additional 2.17 GB download. For offline setup add the 12 numbered files from [v1.6.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.6.0) to the base and vision parts. Use of the model is subject to [CreativeML Open RAIL-M](docs/licenses/CreativeML-OpenRAIL-M.txt), including its Attachment A restrictions.

## Data and planning · M15

Open **Veri ve planlama** in the sidebar. Choose an XLSX or CSV file with headers, a worksheet, label and value columns, number format and chart type. Statistics cover all numeric rows. Charts show the first 24 numeric values. Review the summary draft before sending it to chat. Sent messages enter local history.

Limits are 8 MB, 10,000 data rows, 100 columns and 150,000 cells. No legacy XLS, encrypted workbooks or macros. Formulas are never evaluated. Cached values may be stale and dates may appear as serial numbers. Use UTF-8 or Windows-1254 CSV files.

Under **Takvim ve görevler**, choose a date and enter a task and time. Click a title to edit. Tasks persist in local SQLite. Reminders appear inside the app only while the tab is open. They do not wake the computer. This release was published without testing.

## Personal memory · M14

Open Kişisel hafıza to save a project name and a note of up to 600 characters. Switching projects starts a new conversation. Project notes apply to that project. Personal notes apply across projects. Removing a project deletes its note and moves its chats into General.

Geçmişten hatırla is off by default. Enable it for the current tab until reload to retrieve up to two user excerpts from other conversations by keyword, within the latest 1,500 turns of the selected project. Document queries skip this context. Search questions and answers to reopen a chat.

Tüm sohbetlerden tercih öner scans the last 200 short questions across projects for preference phrases. Choose a suggestion to edit it, then explicitly save it as a global note. Avoid sensitive information. Released without testing.

## Files and tasks · M13

Open **Bilgisayar → Dosyalar ve görevler** to manage the local `workspace` directory. The first approved action creates it. **Belgeye aktar** copies a chat answer into an editable draft. Save plain text to TXT, Markdown or DOCX. Markdown syntax is preserved as text in DOCX.

1. Select **Klasör oluştur**, enter `Ders` and click **Adım ekle**.
2. Choose **Belge oluştur**, enter `Ders/Notes.docx` and the content, then add the step.
3. Review the plan and select **Windows onayına gönder**. Declining the native confirmation leaves files unchanged.

Typed Turkish shortcuts prefill the panel. Try `belge oluştur: Ders/Not.txt | Hello` or `dosya kopyala: Ders/Not.txt | Ders/Copy.txt`. Review and approve manually. A plan contains up to five steps and stops on failure without undoing completed steps. Copy limit is 10 MB. Drafts are limited to 32,000 characters. No deletion, overwriting, voice-triggered file actions or paths outside the workspace. Workspace contents are unencrypted and ignored by Git.

## Vision and task routing

Open **Görsel** to choose a photo, capture a camera frame or share a screen. Inspect the preview and click **Analiz et**. Select **Metni oku** for OCR. Images and answers stay out of chat history. Screen capture stops after one frame. The camera stops after capture or 60 seconds. Verify text and numbers manually.

Automatic mode can route two explicit sequential tasks to different models. Try “12 çarpı 8 hesapla, ardından Python kodunu yaz”. POST /chat/plan previews routing without starting inference. This rule-based pipeline does not execute commands.

## Upgrade and offline setup

Stop LocAI, run git pull --ff-only in the clone and launch LocAI.cmd. The launcher reuses the installed base and adds about 2.28 GB of vision models.

For offline setup, bring the latest source and all numbered parts from three releases into the target computer. Place the 40 ZIP parts from [v1.1.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.1.0) and 13 vision parts from [v1.2.0](https://github.com/EnesKaleci/LocAI/releases/tag/v1.2.0) and all 12 studio parts from v1.6.0 in the same folder. Run this command from the checkout. Use LocAI.cmd to start and LocAI-Kapat.cmd to stop.

~~~powershell
.\tools\Setup-LocAI.ps1 -OfflineFolder D:\LocAI-parts
~~~

Reference system: Windows 11 x64, 16 GB RAM, RTX 3060 Ti 8 GB. The packaged build needs a CUDA 13.5 compatible NVIDIA driver.

## How it works

| Request | Local component |
|---|---|
| General chat or selected documents | Qwen3 8B |
| Programming, debugging or SQL | Qwen2.5 Coder 7B Instruct |
| Math, equations or logic | DeepSeek R1 Distill Qwen 7B |
| Microphone input | whisper.cpp Small or Base |
| Read aloud | Piper Turkish DFKI or Windows Turkish voice |

**Otomatik** selects a model using text patterns. Selected documents take precedence in automatic mode. Short follow-ups can reuse the previous model. Override the selection in Settings. The model name appears below the answer. Routing is heuristic and can be wrong. Generated code is displayed for review.

All three language models use Q4_K_M quantization. The server loads one model at a time and releases it after 15 idle minutes. Switching adds startup latency. With a 4,096-token window, old turns may leave the prompt but remain in the archive.

- **Sesli sohbet** sends speech after a pause, suspends microphone input during playback, then resumes listening. Press Esc to stop. Select the input device, pause duration, voice and automatic playback in Settings. Background speech and names may be misrecognized.
- **Kişisel hafıza** manages editable personal notes. SQLite stores notes and chat history locally. This does not train model weights.
- **Bilgi tabanı** extracts text from PDF, DOCX, DOC, TXT, Markdown and CSV. Select files with **+** and ask a question. SQLite FTS5 retrieves passages and the answer lists their locations. Summaries cover retrieved excerpts. Scanned pages need external OCR.
- **Bilgisayar** provides approved app shortcuts, filename search, screenshots, volume, system status and power actions. Review Windows prompts carefully. Voice-based app launching is disabled. Third-party applications may access the internet.

## Development

Clone the repository and use Python 3.13, Node.js and npm on Windows. Run the setup script before creating the virtual environment. The developer launcher uses the virtual environment. Dependencies may require internet on first install.

```powershell
git clone https://github.com/EnesKaleci/LocAI.git
cd LocAI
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

## Project history and limits

M0–M3 established the hardware baseline and local inference. M4–M7 added FastAPI, the browser UI, persistent storage and retrieval. M8–M10 added speech, resource management and approved desktop actions. Version 1.1.0 introduced routing and Piper. Historical milestone notes under docs/ describe earlier configurations. Autonomous agents remain a prospective feature.

Local endpoints have no authentication. Keep ports 8000 and 8080 on loopback. A new installation stores a DPAPI-protected database in memory/locai.sqlite3. Stop the app before backing it up. No personal chats, notes, screenshots, logs or old backups are included. Review generated answers before relying on them.

## Components and terms

The [MIT license](LICENSE) applies to original LocAI code. Bundled assets, models, libraries and runtimes retain their own terms. Review [third-party notices](THIRD_PARTY.md), especially the non-commercial DFKI training data conditions, before redistribution or commercial use.
