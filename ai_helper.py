import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("AIzaSyAp0V-1suVf1jH5QlgwIkMAbVi35hxxjjs"))

model = genai.GenerativeModel("gemini-pro")

def explain_medicines(meds):

    result = {}

    for med in meds:
        prompt = f"What is {med} medicine used for? Explain in 2 lines."

        response = model.generate_content(prompt)

        result[med] = response.text

    return result
