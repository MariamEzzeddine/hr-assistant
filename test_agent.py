from uuid import uuid4
from agent import agent
from tools import UserContext

# Karim is logged in
user = UserContext(employee_id="E67890")

questions = [
    "My grandfather died. Can I take time off?",
    "Can the company pay for my desk at home?",
    "Can I bring my dog to the office?",
    "How many of my remaining leave days can I carry over to next year?",
]

for question in questions:
    print("\n==========")
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": str(uuid4())}},
        context=user,
    )

    for message in result["messages"]:
        if message.type == "human":
            print("User:", message.text)
        elif message.type == "tool":
            print("Tool result:", message.text[:150])
        elif message.type == "ai":
            for tool_call in message.tool_calls:
                print("Tool call:", tool_call["name"], tool_call["args"])
            if message.text:
                print("Assistant:", message.text)