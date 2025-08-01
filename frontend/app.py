import gradio as gr
import requests

# Function that calls your backend API
def search_book(query):
    response = requests.post("http://localhost:8000/search", json={"query": query})
    if response.status_code == 200:
        results = response.json().get("results", [])
        return "\n\n".join([f"{i+1}. {r['text']} (source: {r['source']})" for i, r in enumerate(results)])
    else:
        return "Error: could not reach backend"

# Create Gradio UI
iface = gr.Interface(
    fn=search_book,
    inputs=gr.Textbox(lines=2, placeholder="Type your question..."),
    outputs="text",
    title="📚 Semantic Book Searcher",
    description="Ask a question and get relevant quotes from the book!",
)

if __name__ == "__main__":
    iface.launch()
