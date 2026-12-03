import os
import json
import requests
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

raw_gemini = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_API_KEY = raw_gemini if raw_gemini.startswith("AIza") else None

raw_paystack_sec = os.getenv("PAYSTACK_SECRET_KEY", "").strip()
PAYSTACK_SECRET = raw_paystack_sec if raw_paystack_sec.startswith("sk_") else None

raw_paystack_pub = os.getenv("PAYSTACK_PUBLIC_KEY", "").strip()
PAYSTACK_PUBLIC = raw_paystack_pub if raw_paystack_pub.startswith("pk_") else "pk_test_demo_mode"


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"paystack_public_key": PAYSTACK_PUBLIC}
    )


@app.post("/initialize-payment")
def initialize_payment(request: Request, email: str = Form(...)):
    if not PAYSTACK_SECRET:
        return JSONResponse(content={"demo": True, "reference": "DEMO_REF"})

    callback_url = str(request.base_url)
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    payload = {
        "email": email,
        "amount": 2000,
        "currency": "ZAR",
        "callback_url": callback_url
    }

    res = requests.post(
        "https://paystack.co",
        json=payload,
        headers=headers,
        timeout=20
    )

    if res.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail=f"Paystack API error ({res.status_code}): Check your sk_test_ key or test in Demo Mode."
        )

    data = res.json()
    return JSONResponse(content={
        "authorization_url": data["data"]["authorization_url"],
        "reference": data["data"]["reference"]
    })


@app.post("/generate-profile")
def generate_profile(
    email: str = Form(...),
    full_name: str = Form(...),
    target_role: str = Form(...),
    experience: str = Form(...),
    languages: str = Form(...),
    reference: str = Form(...)
):
    # DEMO MODE
    if not GEMINI_API_KEY or not PAYSTACK_SECRET:
        demo_output = {
            "about_me": f"Hardworking and reliable {target_role} candidate based in South Africa. Known for punctuality, strong teamwork, and fast learning. Ready to start immediately and add value from day one.",
            "work_duties": f"• Experienced in {experience}\n• Delivered friendly, respectful customer service at all times\n• Maintained a clean, safe, and organized workspace\n• Followed instructions accurately and worked well under pressure",
            "top_skills": [
                target_role,
                "Time Management",
                "Customer Service",
                "Teamwork",
                f"Fluent in {languages}"
            ],
            "practice_quiz": [
                {
                    "question": "1. You see a close friend and co-worker slip a small item into their pocket without paying. What do you do?",
                    "options": [
                        "Ignore it because they are your friend and it is a small item.",
                        "Confront them loudly in front of customers.",
                        "Report it privately to your supervisor or manager immediately.",
                        "Ask them to share it with you after the shift."
                    ],
                    "correct_index": 2,
                    "explanation": "Jobjack assessments test workplace integrity heavily. Ignoring theft or taking a share results in an automatic fail. Reporting privately to management is always the right choice."
                },
                {
                    "question": "2. Your shift starts at 08:00, and taxi traffic is heavy at 07:30. What is the best action?",
                    "options": [
                        "Wait until 08:15 when you arrive and explain why you are late.",
                        "Call or message your manager before 08:00 to let them know your ETA.",
                        "Turn around and go home since you are already late.",
                        "Ask a colleague to clock in for you."
                    ],
                    "correct_index": 1,
                    "explanation": "Proactive communication shows reliability. Never ask someone to clock in for you (that is time-theft) and always notify your manager before your shift starts."
                },
                {
                    "question": f"3. As a {target_role}, a customer complains angrily about a mistake you did not make. How do you respond?",
                    "options": [
                        "Tell them it is not your fault and point them to another worker.",
                        "Stay calm, apologize for the inconvenience, and help resolve the issue.",
                        "Argue back so they know you didn't cause the problem.",
                        "Walk away until they calm down."
                    ],
                    "correct_index": 1,
                    "explanation": "Employers look for emotional control and ownership. Even if you didn't cause the error, staying calm and helping the customer solve it scores highest."
                }
            ],
            "video_question_1": f"Q: Tell us about yourself and why you want to work as a {target_role}?\nSample Answer: 'Good day, my name is {full_name}. I have hands-on experience in {experience}. I am reliable, punctual, and enjoy working with people. I would love the opportunity to bring my strong work ethic to your team.'"
        }
        return JSONResponse(content=demo_output)

    # LIVE MODE
    from google import genai
    from google.genai import types

    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Accept": "application/json"
    }
    res = requests.get(
        f"https://paystack.co{reference}",
        headers=headers,
        timeout=20
    )

    if res.status_code != 200:
        raise HTTPException(
            status_code=402,
            detail=f"Paystack verification error ({res.status_code})."
        )

    payment_data = res.json()
    if not payment_data.get("status") or payment_data["data"]["status"] != "success":
        raise HTTPException(status_code=402, detail="Payment verification failed.")

    if payment_data["data"]["amount"] < 2000:
        raise HTTPException(status_code=402, detail="Insufficient payment amount.")

    ai_client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
    You are an expert South African recruitment coach helping an applicant pass Jobjack applications and situational assessments.
    Generate copy-paste profile sections AND a 3-question multiple-choice Jobjack practice assessment tailored to {target_role}.

    Applicant Details:
    - Name: {full_name}
    - Target Role: {target_role}
    - Past Work / Hustles / Volunteering: {experience}
    - Languages Spoken: {languages}

    Return ONLY valid JSON with these exact keys:
    {{
        "about_me": "A strong 3-4 sentence personal summary highlighting reliability, attitude, and readiness to work.",
        "work_duties": "4-5 bullet points describing their past tasks/skills using strong action words.",
        "top_skills": ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5"],
        "practice_quiz": [
            {{
                "question": "Situational judgement question 1 (workplace honesty/integrity)",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_index": 0,
                "explanation": "Clear explanation of why the correct option passes Jobjack's screening and why other choices fail."
            }},
            {{
                "question": "Situational judgement question 2 (punctuality/reliability/teamwork)",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_index": 1,
                "explanation": "Clear explanation."
            }},
            {{
                "question": "Situational judgement question 3 (handling pressure/customers in {target_role})",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_index": 2,
                "explanation": "Clear explanation."
            }}
        ],
        "video_question_1": "A common Jobjack video interview question for {target_role} followed by a natural 30-second sample answer."
    }}
    """

    response = ai_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )

    return JSONResponse(content=json.loads(response.text))
