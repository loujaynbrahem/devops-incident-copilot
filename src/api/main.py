import gradio as gr
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.agent.agent import run_agent

app = FastAPI(
    title="DevOps Incident Copilot",
    telemetry={"tracing": False, "metrics": False, "logs": False},
)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ask")
async def ask(body: Question):
    try:
        return await run_agent(body.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")


async def ask_ui(question):
    result = await run_agent(question)
    trace = "\n".join(f"- `{t['tool']}` {t['args']}" for t in result["tools_used"])
    return result["answer"], trace or "No tools used"


demo = gr.Interface(
    fn=ask_ui,
    inputs=gr.Textbox(label="Describe the incident", lines=2),
    outputs=[gr.Markdown(label="Diagnosis"), gr.Markdown(label="Tools used")],
    title="DevOps Incident Copilot",
    examples=[
        ["My api service keeps restarting. What is wrong?"],
        ["nginx is down. Diagnose it."],
        ["The db container exited. What happened?"],
    ],
)

app = gr.mount_gradio_app(
    app,
    demo,
    path="/ui",
    theme=gr.themes.Default(primary_hue="blue"),
)
