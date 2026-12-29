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

    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": thread_id}},
            context=UserContext(employee_id=employee_id),
        )
        return result["messages"][-1].text
    except Exception as error:
        print("Error:", error)
        return "Sorry, something went wrong. Please try again."
    
demo = gr.ChatInterface(
    fn=chat,
    title="HR Assistant",
    description="Ask about your leave balance, your details, or interview questions.",
    additional_inputs=[
        gr.Dropdown(choices=DEMO_USERS, value="E67890", label="Logged in as (demo)"),
    ],
    additional_inputs_accordion=gr.Accordion("Demo login", open=True),
)

if __name__ == "__main__":
    demo.launch()