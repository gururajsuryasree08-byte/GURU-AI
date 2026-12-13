# GURU — Agentic AI Starter

GURU is a Streamlit learning app with a bounded agent loop, calculator, public web search, task planning, and SQLite notes/history. It supports **Gemini hosted free-tier mode** (no model download), **local Ollama mode** (no API key), and optional OpenAI API mode.

## Choose a mode

- **Hosted free tier · Gemini** avoids downloading a model. It needs a Google AI Studio API key and internet. Requests are sent to Google. Free tier limits apply, can change, and are not a guarantee of unlimited free access. Google currently states that free-tier content may be used to improve its products; avoid sending sensitive information. Do not enable billing if you want to avoid paid API use. See [Gemini pricing and data terms](https://ai.google.dev/gemini-api/docs/pricing).
- **Local demo · Ollama** runs the model on your computer and does not require an API key or paid model calls. Ollama and its model use disk space and require a one-time download. The web search tool, if used, connects to the public internet.
- **Optional paid API · OpenAI** appears in the app only when `OPENAI_API_KEY` is present in your private `.env` file. API requests may incur charges. You can leave the key blank and use local mode.

The app displays the active mode in its sidebar. Local chat history and notes stay under the local `local` profile in `guru_memory.sqlite3`. For a hosted demo, `GURU_PUBLIC_MODE=true` gives each browser session a separate random profile; its data does not follow the visitor to another browser or device and is cleaned up after seven inactive days when the app next receives a request.

## Windows setup (beginner friendly)

1. Install **Python 3.10 or newer** from [python.org](https://www.python.org/downloads/windows/). During setup, select **Add Python to PATH**.
2. Choose how you want GURU to run its AI:
   - For Gemini, no model installation is needed. Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey). The Gemini free tier has limits and Google may use free-tier content to improve its products; avoid sensitive prompts. Do not enable billing if you want to avoid paid API use.
   - For a model running on your computer, install **Ollama for Windows** from [ollama.com/download](https://ollama.com/download).
3. Open PowerShell in this project folder. In File Explorer, you can open the folder, click the address bar, type `powershell`, and press Enter.
4. Create a private Python environment and install the app packages:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   py -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   If PowerShell blocks activation, use Command Prompt instead and run `.venv\Scripts\activate.bat`, then continue with the install commands.

5. **For Gemini:** copy `.env.example` to `.env`, paste your key after `GEMINI_API_KEY=`, and keep the `GURU_PROVIDER=gemini` setting. The app selects Gemini when the key exists. No model download is needed. If the key is blank, GURU falls back to local Ollama mode.

   **For Ollama instead:** download the default local model once:

   ```powershell
   ollama pull qwen2.5:3b
   ```

   Keep Ollama running while you use GURU. The app expects its local service at `http://localhost:11434`. To select Ollama, set `GURU_PROVIDER=ollama` in `.env`.

6. Start the app by double-clicking **Start GURU.bat** in the project folder. The first run creates the Python environment and installs packages if needed. If `.env` does not exist, it creates and opens it so you can add your Gemini key. Keep the black window open while GURU is running.

   You can also start it from PowerShell:

   ```powershell
   streamlit run app.py
   ```

7. Open the local address Streamlit prints (usually `http://localhost:8501`) in your browser. Pick the provider you configured in the sidebar.

If your browser shows an **Install** prompt, you can install GURU as a browser app for a separate window and an app-list shortcut. Start **Start GURU.bat** first each time; the server window must stay open while you use GURU. Close that window with Ctrl+C when finished.

For local mode, no API key is required. To change the local model or Ollama address, edit `OLLAMA_MODEL` or `OLLAMA_BASE_URL` in `.env` and run `ollama pull <model-name>` first.

## Optional OpenAI API mode

Only use this if you choose to use a paid API. Add your own key to `.env` and set `GURU_PROVIDER=openai`. Restart Streamlit; the OpenAI choice will appear in the sidebar. API charges are separate from ChatGPT subscriptions and may apply. Keep `.env` private and never paste a real key into source files, screenshots, or a public repository.

## Prepare a hosted demo

The app can run as a small public demo with session-isolated chat and notes, but it has no user accounts. Each visitor gets a separate browser-session profile; visitors cannot retrieve it on another device, and old session data is removed after seven inactive days when the app next receives a request. Do not collect sensitive information. The Gemini key and free-tier quota are shared by all visitors, so keep Google billing disabled and expect the free quota to run out if the link is widely shared.

For Streamlit Community Cloud or a similar Streamlit host:

1. Put the reviewed project files in a GitHub repository. `.gitignore` excludes `.env`, SQLite files, and virtual environments. Never upload your `.env` or a database containing private conversations.
2. Connect the repository to the host and choose `app.py` as the app entry point.
3. In the host's private **Secrets** settings, add:

   ```toml
   GURU_PROVIDER = "gemini"
   GURU_PUBLIC_MODE = "true"
   GEMINI_API_KEY = "paste-your-key-here"
   ```

   Keep the key out of GitHub. Do not enable billing on the Google project if you want to avoid paid Gemini API use. Google free-tier limits and data terms apply.

The app reads these host secrets without a `.env` file. Keep the host to one app instance unless the database is moved to a properly shared persistent store. The current project is suitable only for a small learning demo; add stronger abuse controls, monitoring, and a privacy notice before a larger public launch. See [DEPLOYMENT.md](DEPLOYMENT.md).

## Use from another device on your home Wi-Fi

The app can be opened on another device on the same trusted Wi-Fi using the Network URL shown by Streamlit. Your computer and Ollama must stay on. This is for a private home network; it is not public hosting. Do not forward the app or Ollama port through your router.

## Examples

- “Create a 7-day revision plan for linear algebra.”
- “Calculate (45 * 12) / 3 and show the steps.”
- “Research recent beginner-friendly explanations of agentic AI and summarise them with links.”
- “Save a note titled Vector spaces containing this definition: ...”
- “Show my saved notes.”

## Project files

- `app.py`: Streamlit interface and provider status.
- `guru/agent.py`: provider selection, bounded model/tool loop, Ollama local HTTP connection.
- `guru/tools.py`: allowlisted calculator, search, planning, and notes tools.
- `guru/store.py`: local SQLite chat history and notes.
- `guru/config.py`: provider and model settings.
- `DEPLOYMENT.md`: local versus public hosting guidance.

## Safety and limitations

This is a learning starter, not a production service. It does not send messages, make purchases, publish content, modify accounts, run shell commands, or execute arbitrary code. Public mode isolates data by anonymous browser session but does not provide accounts or strong abuse protection. Gemini prompts are sent to Google; free-tier data terms apply. Read `DEPLOYMENT.md` before making the app publicly reachable.
