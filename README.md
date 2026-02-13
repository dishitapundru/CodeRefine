# CODEXA – AI Code Review & Rewrite Agent

CODEXA is an AI-powered tool that helps developers detect bugs, understand why they occur, fix them with clean optimized code, and view the expected output — all in one workflow.

## Problem Statement
Developers spend a lot of time finding and fixing bugs instead of building new features.  
Manual code reviews are slow and depend on experienced developers.  
Existing tools detect errors but do not clearly explain why they happen or how to fix them, which reduces productivity.

## Solution
CODEXA acts as an intelligent code reviewer that:
- Detects bugs and bad coding practices
- Explains where the bug occurs, why it happens, and how to fix it
- Generates a single corrected and optimized version of the code
- Predicts the expected output after fixing the code

This allows developers to focus on core logic and innovation rather than repetitive debugging.

## Technologies Used
- Frontend: HTML, CSS, JavaScript  
- Backend: FastAPI (Python)  
- AI Model: LLaMA via Groq API  

## How to Run
1. Install dependencies  
   `pip install -r requirements.txt`

2. Set Groq API key  
   `set GROQ_API_KEY=your_api_key`

3. Start backend  
   `uvicorn app:app --reload`

4. Open `index.html` in the browser

## Conclusion
CODEXA doesn’t just fix code — it explains bugs, improves code quality, and saves developer time.
