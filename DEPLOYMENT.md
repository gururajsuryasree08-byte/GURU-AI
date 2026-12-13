# Running GURU locally and hosting it publicly

This guide explains the choices; it does not deploy the app.

## Run on your own computer

Start Streamlit with `streamlit run app.py` and choose **Local demo · Ollama**. Ollama and the selected model must be installed and running on that same computer. In this configuration, model inference stays on that computer and does not require an API key or paid model API. The initial Ollama model download needs internet and disk space. The optional web search tool also uses the internet. SQLite stores the chat and notes in a local file beside the project.

You can share access temporarily with another device on your trusted home Wi-Fi, but the computer must stay on. Do not expose Streamlit's development server or Ollama's port directly to the public internet.

## What “public hosting” means

A hosted app runs on a server that other people can reach over the internet. It is not the same as running GURU locally: the hosted server needs its own model runtime or a remote model provider. Ollama installed on your personal computer is not automatically available to a cloud host. Pointing a public server at a home Ollama endpoint would expose that computer and is not a safe shortcut.

There are three broad model setups:

1. **Local model on the hosting server:** install and operate Ollama on a server with enough memory and compute for the chosen model, and keep the Ollama endpoint private to the app. Inference uses that server's resources rather than a paid model API, but the server, storage, bandwidth, and uptime may still cost money. A “free” hosting plan may not have enough resources or allow a persistent model service.
2. **Gemini hosted free tier:** configure a Google AI Studio key as a host secret and set `GURU_PROVIDER=gemini`. Requests leave your server and go to Google. Limits apply and Google says free-tier content may be used to improve its products. Do not enable billing if you want to avoid paid API usage. Check current terms and eligibility before sharing the service publicly.
3. **Remote paid model API:** configure a provider key as a secret in the hosting service and select the matching provider. Model requests leave the host and can incur provider charges. Never put the key in source code or a committed `.env` file.

Either setup still needs a hosting service. Review its price, data handling, persistence, access controls, and resource limits before choosing it. This repository does not select a host or configure an account.

## Public demo safety

Set `GURU_PUBLIC_MODE=true` in the host's secrets. Each browser session receives a random server-side owner ID, and all chat/history/note queries are scoped to that ID. A visitor cannot retrieve another session's saved data through the app. This is anonymous session isolation, not login or account security: saved notes do not follow a visitor to another browser or device. Inactive session data is pruned after seven days when the app next receives a request.

The app still uses a local SQLite file on the host. Treat this as a small demo on one app instance, not a production database. Host rebuilds may erase it, and multiple app instances would each have separate copies. Do not collect sensitive information. Add authentication, robust per-user persistence, platform-level abuse protection, monitoring, and a privacy notice before offering an account-based or larger public service.

The Gemini API key and free-tier quota are shared by visitors. Keep billing disabled if you want to avoid paid API use; the free quota may be exhausted and requests may stop working. Google states that free-tier content may be used to improve its products. Search uses the public internet. Do not expose the local Ollama service or a development server directly to the internet.

## Generic hosting preparation

For a host that supports Python web apps, the usual preparation is:

1. Put the project in a repository that contains only reviewed source and public configuration examples. Confirm `.env`, API keys, local databases, and private user data are excluded.
2. Configure the host to install packages from `requirements.txt` and start the app with `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT` (adapt the port syntax to the selected host).
3. Decide whether that server will run Ollama itself or whether the app will use Gemini or a paid remote model provider. Set `GURU_PROVIDER` and model endpoint/name in the host's environment settings.
4. Add remote provider credentials only through the host's secret manager. For a Gemini demo, set `GURU_PROVIDER="gemini"`, `GURU_PUBLIC_MODE="true"`, and `GEMINI_API_KEY="..."` as top-level secrets. Do not add them to this repository or build logs.
5. Start with a small trusted audience, keep Google billing disabled, and explain that its free-tier quota is shared and session data is temporary.

These are general steps. Hosting services differ, and this project has not been deployed or tested on any hosting provider.
