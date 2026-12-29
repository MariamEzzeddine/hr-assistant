from policy_search import chunks, search_policies

print("Chunks:", len(chunks))

questions = [
    "Can I work from home?",
    "When do I get paid?",
    "I'm having a baby. How much time off do I get?",
]

for question in questions:
    print("\n==========")
    print("Question:", question)
    for chunk, score in search_policies(question):
        print(f"  {score:.2f}  {chunk.metadata['topic']}")