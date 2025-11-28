
#
# from groq import Groq
# import base64
# import os
#
# from dotenv import load_dotenv
#
# # Load environment variables from .env file
# load_dotenv()
# api_key = os.getenv("groq_key")
#
#
# client = Groq(api_key=api_key)
#
# image_path = r"Multi-dimensional-rag\pages_with_images\page_63.jpg"
# with open(image_path, "rb") as f:
#     image_bytes = f.read()
# image_b64 = base64.b64encode(image_bytes).decode("utf-8")
#
# # Create chat completion with vision model
# completion = client.chat.completions.create(
#     model="meta-llama/llama-4-scout-17b-16e-instruct",  # Vision-enabled model
#     messages=[
#         {
#             "role": "user",
#             "content": [
#                 {"type": "text", "text": """
#                 You are an expert Data Analyst and Accessibility Specialist. Your task is to convert the provided document images into precise, data-rich natural language reports.
#                 Primary Goal: Complete data retrieval. Do not summarize or simplify. Assume the user cannot see the image and relies entirely on your text to reconstruct the dataset.
#
# General Instructions (Apply to all images):
#
# Context: Start by stating the Title, Subtitle, and Source of the graphic.
#
# Axes & Units: Explicitly state what the X and Y axes represent and the units of measurement (e.g., "Y-axis represents GDP in Billions USD").
#
# No Hallucinations: If a specific number is not written, estimate it as accurately as possible based on the axis grid lines (e.g., "The bar ends just below the 50 mark, approximately at 48").
#
# Specific Instructions by Chart Type (Apply based on visual):
#
# IF Line Graph (Trends):
#
# Do not just describe the trend (e.g., "It went up").
#
# Instead, report the Start Point, the End Point, and every Peak/Trough in between.
#
# Format: "In [Year], the value started at [Value]. It peaked in [Year] at [Value] before dropping to [Value] in [Year]."
#
# IF Bar/Column Chart (Comparisons):
#
# List every category on the axis.
#
# State the specific numerical value for each bar. If the bars are grouped (e.g., 2023 vs 2024), report both values for that category.
#
# IF Pie/Donut Chart (Composition):
#
# List every slice in descending order of size.
#
# State the label and the exact percentage or value associated with it.
#
# IF Scatter/Bubble Plot (Distribution):
#
# Identify the Quadrants (e.g., Top-Right means High Cost, High Reward).
#
# List specific labeled points and their coordinate values (X, Y).
#
# IF Heatmap/Matrix:
#
# Identify the "Hot" (highest values) and "Cold" (lowest values) areas.
#
# Read out the specific data values for key cells.
#
# Output Format: Provide the response in full sentences. Use bolding for category names or dates to make the data scannable.
#
#
#                 """},
#                 {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}}
#             ]
#         }
#     ],
#     temperature=1,
#     max_completion_tokens=1024,
#     top_p=1,
#     stream=False
# )
#
# print(completion.choices[0].message)
#
#

