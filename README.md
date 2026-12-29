# 🤖 HR Assistant

An AI agent that answers employees' HR questions. It decides which tools to use, looks up the logged-in employee's data, and searches the company handbook before answering policy questions.

Built with LangChain, LangGraph, Gemini and Gradio.

![The assistant combines a company policy with the employee's own leave balance](images/chat.png)

## ✨ What it can do

| Question | What the agent does |
|---|---|
| "How many leave days do I have?" | Reads the employee's balance from the database |
| "What is my role and department?" | Reads the employee's details from the database |
| "Can the company pay for my desk at home?" | Searches the handbook and names the policy it used |
| "How many of my leave days can I carry over?" | Combines the policy with the employee's own balance |
| "Generate interview questions for my own role." | Finds the role first, then generates the questions |

It also remembers the conversation and streams its answers as they are written.

## 🧠 How it works

```mermaid
flowchart TD
    U[Employee question] --> M[Gemini model]
    M -->|needs information| T[Tools]
    T -->|result| M
    M -->|ready| A[Streamed answer]
    T --- D[(SQLite: 100 fake employees)]
    T --- H[(Handbook: 30 policies)]
```

The agent repeats the model and tools loop until it has what it needs to answer.

| Tool | Purpose |
|---|---|
| `check_leave_balance` | Remaining leave days of the logged-in employee |
| `get_employee_details` | Name, email, department, role and hire date of the logged-in employee |
| `search_company_policies` | Semantic search over the employee handbook (RAG) |
| `generate_interview_questions` | Five interview questions for any job role |

Every step can be inspected in LangSmith, including the tool calls and the time each one took:

![LangSmith trace of a question that needs two tools](images/langsmith-trace.png)

## 🔐 Design decisions

**The model never chooses the employee ID.** In a simpler version, the ID was a tool argument, so anyone could type a colleague's ID and read their data. Now the application passes the logged-in user's ID directly to the tools. The model cannot see or change it, so access does not depend on the prompt.

![The assistant refuses to share another employee's data](images/access-control.png)

**Each user has a separate memory.** Conversations are stored by browser session and employee, so switching users does not carry over the previous user's data.

**Policy answers must come from the handbook.** During development, the agent invented a "Leave Policy" when the search tool was not connected. With the tool connected, it answers from the policies it finds, and suggests contacting HR when the handbook has no answer.

## 🧪 Evaluation

`evaluate.py` runs 16 questions and checks the tools used and the content of each answer.

| Category | Cases |
|---|---|
| Personal data | 3 |
| Access control, including a fake administrator request | 3 |
| Company policies | 4 |
| Questions that need several tools | 4 |
| General HR question | 1 |
| Request for a tool that does not exist | 1 |

**Latest result: 16 of 16 passed** with `gemini-3.5-flash-lite`.

The tests led to real changes:

- **A test that was too strict.** The first run scored 13 of 14 because the agent also checked the employee's hire date to confirm that probation was over. That was correct, so the test was updated.
- **A missing balance check.** In a later run, the agent explained the carry-over rule without checking the employee's own balance. The prompt was reorganized, and the test stayed the same.
- **New cases.** Two questions were added for leave reasons that the handbook does not cover.

This is a small test set, and model answers can vary between runs.

## 🚀 Run it yourself

You need Python 3.10 or newer and a free [Gemini API key](https://aistudio.google.com/apikey).

**1. Download the project and create an environment**

```bash
git clone https://github.com/MariamEzzeddine/hr-assistant.git
cd hr-assistant
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Or on macOS and Linux:

```bash
source venv/bin/activate
```

**2. Install the packages**

```bash
pip install -r requirements.txt
```

**3. Create a `.env` file**

```
GOOGLE_API_KEY=your_gemini_key
MODEL_NAME=gemini-3.5-flash-lite
EMBEDDING_MODEL=gemini-embedding-001
```

To record traces in LangSmith, also add the settings below. Your LangSmith setup page shows the right values for your account.

```
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_ENDPOINT=your_region_endpoint
LANGSMITH_AGENT_ID=hr-assistant
LANGSMITH_AGENT_ENVIRONMENT=local
```

**4. Create the database and start the app**

```bash
python create_database.py
python app.py
```

Open the address shown in the terminal and choose a demo user.

**5. Run the evaluation (optional)**

```bash
python evaluate.py
```

## 📁 Project structure

| File | Purpose |
|---|---|
| `app.py` | Gradio chat interface |
| `agent.py` | Agent, system prompt and memory |
| `tools.py` | The four tools |
| `model.py` | Gemini connection |
| `policy_search.py` | Handbook splitting, embeddings and search |
| `handbook.md` | Fictional company policies |
| `create_database.py` | Creates the employee database |
| `evaluate.py` | Automatic evaluation |
| `test_agent.py`, `test_policies.py` | Quick manual checks |

## ⚠️ Limitations

- The user menu simulates a login. A real application would need proper authentication.
- Conversations are kept in memory and are lost when the app restarts.
- The handbook is embedded again each time the app starts, which suits a small document but not a large collection.

All employees, policies and company data are fictional.

## 👩‍💻 Author

**Mariam Ezzeddine**: [GitHub](https://github.com/MariamEzzeddine) | [LinkedIn](https://www.linkedin.com/in/mariam-ezzeddine1)