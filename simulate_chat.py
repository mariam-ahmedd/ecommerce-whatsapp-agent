
from agent import chat_with_agent



def main():
    print("=" * 50)
    print("       E-Commerce AI Shopping Assistant")
    print("=" * 50)
    print("Type 'exit' or 'quit' to end the conversation.")
    print()

    customer_name = input("Enter your name: ").strip()

    if not customer_name:
        customer_name = "Guest"

    print(f"\nWelcome {customer_name}!")
    print("How can I help you today?\n")
    
    history = []

    while True:
        user_message = input(f"{customer_name}: ").strip()

        if user_message.lower() in ["exit", "quit"]:
            print("\nThank you for visiting our store!")
            break

        if not user_message:
            continue

        message = (
            f"The customer's name is {customer_name}. "
            f"Customer message: {user_message}"
        )

        response, history = chat_with_agent(message, history)

        print(f"\nAI Assistant: {response}\n")


if __name__ == "__main__":
    main()
