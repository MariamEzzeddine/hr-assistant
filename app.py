import gradio as gr
from agent import agent, memory
from tools import UserContext

DEMO_USERS = [
    ("Karim Nassar (Accountant)", "E67890"),
    ("Lina Haddad (Software Engineer)", "E12345"),
    ("Maya Khoury (HR Manager)", "E24680"),
]


def chat(message, history, employee_id, request: gr.Request):
    thread_id = f"{request.session_hash}-{employee_id}"
    if not history:
        memory.delete_thread(thread_id)

    answer = ""
    try:
        for chunk, metadata in agent.stream(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": thread_id}},
            context=UserContext(employee_id=employee_id),
            stream_mode="messages",
        ):
            if metadata["langgraph_node"] == "model" and chunk.text:
                answer += chunk.text
                yield answer
    except Exception as error:
        print("Error:", error)
        yield "Sorry, something went wrong. Please try again."


demo = gr.ChatInterface(
    fn=chat,
    title="HR Assistant",
    description="Ask about your leave, your details, company policies or interview questions.",
    additional_inputs=[
        gr.Dropdown(choices=DEMO_USERS, value="E67890", label="Logged in as (demo)"),
    ],
    additional_inputs_accordion=gr.Accordion("Demo login", open=True),
)

if __name__ == "__main__":
    demo.launch()