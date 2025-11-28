from graph_builder import build_graph
from dotenv import load_dotenv

# Load env variables (GROQ_API_KEY, AWS_PROFILE, etc.)
load_dotenv()

if __name__ == "__main__":
    # Initialize the graph
    app = build_graph()

    user_query = "What is the Medium-term target for renewable power in Saudi Arabia?"

    print(f" Query: {user_query}")

    # Run the workflow
    result = app.invoke({"query": user_query})

    print("\n Final Answer:\n")
    print(result["answer"])