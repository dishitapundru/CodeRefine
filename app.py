# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from groq import Groq

# app = FastAPI(title="CODEXA Backend")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# client = Groq()

# class CodeRequest(BaseModel):
#     language: str
#     code: str

# @app.post("/analyze")
# def analyze_code(request: CodeRequest):
#     language = request.language
#     code = request.code

#     # -------- BUGS & ISSUES --------
#     review = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[{
#             "role": "user",
#             "content": f"""
# You are an AI bug detection system.

# Analyze the following {language} code.

# If the code is correct:
# Respond exactly:
# "No issues found. The code is correct ✅."

# If the code has issues:
# Explain each issue with:
# - Where it occurs
# - Why it happens
# - Impact on execution
# - How to fix it

# Do NOT include any corrected code.

# Code:
# {code}
# """
#         }]
#     )

#     # -------- FIXED & OPTIMIZED CODE --------
#     fix = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[{
#             "role": "user",
#             "content": f"""
# Rewrite the following {language} code.

# Output format (STRICT):
# 1. One or two short lines explaining what was fixed.
# 2. Then write:
# === FINAL CORRECTED CODE ===
# 3. Then provide ONLY the corrected code.

# Rules:
# - If the code is already correct:
#   Say "The code is already correct ✅. No changes were required."
#   Then show the SAME code.
# - Do NOT include long explanations.
# - Do NOT include multiple code versions.

# Code:
# {code}
# """
#         }]
#     )

#     # -------- EXPECTED OUTPUT --------
#     output = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[{
#             "role": "user",
#             "content": f"""
# Predict the output of the following {language} program
# AFTER fixes are applied.

# Output format:
# 1. One short line explaining the output.
# 2. Then show the output.

# Keep it concise.

# Code:
# {code}
# """
#         }]
#     )

#     return {
#         "bugs": review.choices[0].message.content.strip(),
#         "fixed_code": fix.choices[0].message.content.strip(),
#         "output": output.choices[0].message.content.strip()
#     }

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)










import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
import uvicorn

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="CODEXA: High-Speed AI Code Auditor")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq Client
# Tip: Ensure you've run 'export GROQ_API_KEY=your_key_here' in your terminal
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class CodeRequest(BaseModel):
    language: str
    code: str

@app.post("/analyze")
async def analyze_code(request: CodeRequest):
    lang = request.language
    user_code = request.code
    
    # Using Llama 3.3 70B for the best balance of speed and reasoning
    MODEL = "llama-3.3-70b-versatile"

    # --- AGENT 1: PRACTICAL BUG AUDITOR ---
    # This prompt is strictly tuned to ignore "fake" issues like missing \n
    bug_prompt = f"""
    You are a Senior Software Engineer. Review this {lang} code for ACTUAL bugs.
    
    RULES:
    1. If the code is functionally correct, respond ONLY with "No issues found. The code is correct ✅."
    2. IGNORE: missing newlines (\\n), missing file-end newlines, and lack of error handling for simple prints.
    3. ONLY report: Syntax errors, logic flaws, memory leaks, or security risks.
    
    CODE:
    ```{lang.lower()}
    {user_code}
    ```
    """

    # --- AGENT 2: CLEAN CODE REWRITER ---
    fix_prompt = f"""
    Rewrite the following {lang} code to be "Industry Grade". 
    Improve variable naming and structure.
    Output: 
    1. A brief 1-sentence summary of what you improved.
    2. The line: === FINAL CORRECTED CODE ===
    3. The code inside a markdown block.

    CODE:
    ```{lang.lower()}
    {user_code}
    ```
    """

    # --- AGENT 3: EXECUTION PREDICTOR ---
    output_prompt = f"""
    Predict the exact console output of this {lang} code. 
    If it requires input, state "Requires User Input". If it crashes, state the error.
    
    CODE:
    ```{lang.lower()}
    {user_code}
    ```
    """

    # Parallel-style execution (Sequential for simplicity, but Groq is fast enough)
    bug_res = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": bug_prompt}], temperature=0.1)
    fix_res = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": fix_prompt}], temperature=0.3)
    out_res = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": output_prompt}], temperature=0.0)

    return {
        "bugs": bug_res.choices[0].message.content.strip(),
        "fixed_code": fix_res.choices[0].message.content.strip(),
        "output": out_res.choices[0].message.content.strip()
    }

# Serve static files
@app.get("/")
async def read_index():
    return FileResponse("index.html")

@app.get("/analyze.html")
async def read_analyze():
    return FileResponse("analyze.html")

@app.get("/result.html")
async def read_result():
    return FileResponse("result.html")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
