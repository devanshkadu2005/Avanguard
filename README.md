# Avanguard

A chatbot that checks every message and every AI reply for attacks and personal details before letting them through.

https://github.com/user-attachments/assets/16142cf7-944c-472a-ac81-bb0593d5ea72

The video runs on one computer with a small local AI model, made-up contact details, and the waiting time cut out.

## What it does

- Removes emails, phone numbers and card numbers from a message before it is stored or sent to the AI.
- Blocks messages that try to override the AI's instructions (prompt injection).
- Checks the AI's reply for unsafe content and for anything an admin has banned.
- Gives admins a dashboard showing each check for each message.

## How it works

```mermaid
flowchart TD
    U[Message] --> P[Remove personal details]
    P --> I{Injection check}
    I -->|known pattern or AI judge says attack| B[Blocked]
    I -->|clean| L[AI writes a reply]
    L --> S{AI judge checks the reply}
    S -->|unsafe| B
    S --> R{Admin's rules}
    R -->|breaks a rule| B
    R -->|fine| A[Reply shown]
    P & I & L & S & R -.-> D[(Postgres log)]
```

1. `validators/pii.py` replaces personal details with labels such as `[EMAIL_ADDRESS_REDACTED]`. Everything after this step sees only the cleaned text.
2. `validators/injection.py` compares the message with known attack patterns, then asks an AI judge. If the judge finds a new attack, its pattern waits for an admin to approve it.
3. `adapters/openai.py` sends the cleaned message to the chat model.
4. A second AI judge reads the reply, and `validators/rules.py` applies the admin's rules to it. If the reply fails, the AI gets one more try.
5. `pipeline/orchestrator.py` runs these steps, logs each one, and decides the result. If a check cannot run, the message is blocked.

## Tech stack

| Tool | Why |
|---|---|
| FastAPI | Small Python API that checks the shape of every request |
| Llama 3.1 8B through NVIDIA's API | Writes the replies and acts as the judge |
| Postgres on Supabase | Stores chats, rules, attack patterns and the log of checks |
| React and Vite | The chat page and the admin dashboard |
| Vercel | Hosts the site and the API at one address |

## Run it locally

You need Python 3.12, Node.js, a Postgres database and an NVIDIA API key. These commands are for Windows PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in `.env`, then create the tables and start the API:

```powershell
python -m db.migrations
uvicorn main:app --port 8000
```

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The admin dashboard is at `/admin/login`.

### Tests

`test_security.py` attacks the API the way a stranger could. It fakes the AI and needs a throwaway local database; the commands are at the top of the file.

## Who built it

Avanguard is a team project by Pragya Richa, Devansh Kadu, Aditya Kale and Ansh Pandey, with Prof. Deepa Abin.
Devansh Kadu wrote the code in this repository.

## Limits

- The checks for personal details are patterns, so they miss names, addresses and unusual formats.
- The judges are AI models and can be wrong in both directions.
