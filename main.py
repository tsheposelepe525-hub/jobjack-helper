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

SUPPORT_WHATSAPP = os.getenv("SUPPORT_WHATSAPP", "27700000000")
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "support@jobjackhelper.co.za")


def get_price_cents(email: str) -> int:
    """Returns 1000 (R10) for first-time emails, 2000 (R20) for returning emails."""
    if not PAYSTACK_SECRET:
        return 1000
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        res = requests.get(
            f"https://paystack.co{email.strip().lower()}",
            headers=headers,
            timeout=10
        )
        if res.status_code == 200 and res.json().get("status"):
            txns = res.json().get("data", {}).get("transactions", [])
            if any(t.get("status") == "success" for t in txns):
                return 2000
    except Exception:
        pass
    return 1000


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"paystack_public_key": PAYSTACK_PUBLIC, "support_whatsapp": SUPPORT_WHATSAPP, "support_email": SUPPORT_EMAIL}
    )


@app.post("/initialize-payment")
def initialize_payment(request: Request, email: str = Form(...)):
    amount_cents = get_price_cents(email)
    if not PAYSTACK_SECRET:
        return JSONResponse(content={"demo": True, "reference": "DEMO_REF", "amount_zar": amount_cents // 100})

    base = str(request.base_url)
    callback_url = base.replace("http://", "https://") if "onrender.com" in base else base
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    res = requests.post(
        "https://paystack.co",
        json={"email": email.strip(), "amount": amount_cents, "currency": "ZAR", "callback_url": callback_url},
        headers=headers,
        timeout=25
    )
    if res.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Paystack API error ({res.status_code}): {res.text[:140]}")
    data = res.json()
    return JSONResponse(content={
        "authorization_url": data["data"]["authorization_url"],
        "reference": data["data"]["reference"],
        "amount_zar": amount_cents // 100
    })


def build_demo_output(full_name: str, target_role: str, experience: str, languages: str):
    q_bank = [
        ("A friend at work pockets a R20 snack without paying. What do you do?", ["Ignore it.", "Shout publicly.", "Report privately to your supervisor.", "Ask to share it."], 2, "Integrity is critical on Jobjack; always report theft privately."),
        ("A customer pays R200 for R137.50 in goods. What is the change?", ["R52.50", "R62.50", "R63.50", "R72.50"], 1, "R200.00 - R137.50 = R62.50."),
        ("Taxi traffic delays you before an 08:00 shift. What do you do?", ["Explain at 08:20.", "Call your manager before 08:00.", "Go home.", "Ask a friend to clock in."], 1, "Always notify your manager before shift start."),
        ("You unpack 12 boxes with 24 cans each. Total cans?", ["248", "268", "288", "312"], 2, "12 x 24 = 288 cans."),
        ("An angry customer complains about another worker's mistake. Response?", ["Blame the coworker.", "Stay calm, apologize, and help fix it.", "Argue back.", "Walk away."], 1, "Ownership and calmness pass customer service checks."),
        ("You spot a wet spill in a busy aisle while rushing. First step?", ["Finish packing first.", "Guard/sign the spill and clean immediately.", "Walk past.", "Wait for cleaners."], 1, "Safety always comes before speed."),
        ("An R80 item is 25% OFF. New price?", ["R55", "R60", "R65", "R75"], 1, "25% of R80 is R20; R80 - R20 = R60."),
        ("You don't understand a supervisor's instruction. Best action?", ["Guess.", "Politely ask for clarity right away.", "Do another job.", "Wait until shift end."], 1, "Clarifying prevents costly mistakes."),
        ("Two coworkers argue loudly near customers. What do you do?", ["Join in.", "Film it.", "Calmly ask them to take it to the back office.", "Laugh."], 2, "De-escalating protects customer experience."),
        ("You find a customer's lost wallet near the entrance. Action?", ["Keep cash.", "Leave it.", "Hand immediately to manager/security.", "Wait outside."], 2, "Immediate handover proves 100% honesty.")
    ]
    quiz = [
        {"question": f"{i+1}. [{target_role}] {q_bank[i % 10][0]}", "options": q_bank[i % 10][1], "correct_index": q_bank[i % 10][2], "explanation": q_bank[i % 10][3]}
        for i in range(30)
    ]
    v_topics = [
        ("Tell us about yourself.", f"Good day, I am {full_name}. I have experience in {experience}, speak {languages}, and bring strong punctuality and teamwork to {target_role}."),
        ("How do you handle busy rush periods?", "I stay calm, prioritize urgent tasks first, and communicate clearly with my team."),
        ("Give an example of teamwork.", f"During my work in {experience}, I helped teammates finish stock and customer tasks on deadline."),
        ("What if you see a coworker stealing?", "I would immediately report it privately to my supervisor."),
        ("Why should we hire you?", f"I am reliable, learn fast, and already have hands-on skills in {experience}."),
        ("How do you handle an angry customer?", "I listen politely, apologize for the frustration, and solve the issue or call a manager."),
        ("Can you work weekends and holidays?", "Yes, I am fully flexible with shifts, weekends, and public holidays."),
        ("What is your biggest strength?", "Punctuality and following instructions accurately without constant supervision."),
        ("How do you handle a mistake?", "I own up immediately, inform my supervisor, and fix it carefully."),
        ("Where do you see yourself in 2 years?", f"Growing into a senior or supervisory role after excelling as a {target_role}.")
    ]
    return {
        "about_me": f"Reliable, energetic {target_role} candidate in South Africa with experience in {experience}. Fluent in {languages}, punctual, and ready to start immediately.",
        "work_duties": f"• Executed {experience} duties accurately\n• Delivered polite customer service\n• Maintained a clean, safe workspace\n• Worked well in fast-paced teams",
        "top_skills": [target_role, "Customer Service", "Stock & Cash Accuracy", "Teamwork", f"Fluent in {languages}"],
        "cv_tips": {
            "required_documents": ["Certified SA ID copy (<3 months old)", "Matric / highest school certificate", "Proof of residence", "Stamped bank confirmation letter", "2 contactable references"],
            "recruiter_keywords": [target_role, "Punctual", "Customer Service", "Stock Control", "Teamwork", "Shift Ready"],
            "profile_tip": f"Complete 100% of your Jobjack profile, add a neat photo, and put '{target_role}' in your headline."
        },
        "practice_quiz": quiz,
        "video_questions": [{"question": f"Video Q{i+1}: {q}", "sample_answer": a} for i, (q, a) in enumerate(v_topics)]
    }


@app.post("/generate-profile")
def generate_profile(
    email: str = Form(...), full_name: str = Form(...), target_role: str = Form(...),
    experience: str = Form(...), languages: str = Form(...), reference: str = Form(...)
):
    if not GEMINI_API_KEY or not PAYSTACK_SECRET:
        return JSONResponse(content=build_demo_output(full_name, target_role, experience, languages))

    from google import genai
    from google.genai import types

    headers = {"Authorization": f"Bearer {PAYSTACK_SECRET}", "Accept": "application/json", "User-Agent": "Mozilla/5.0"}
    res = requests.get(f"https://paystack.co{reference}", headers=headers, timeout=25)
    if res.status_code != 200 or not res.json().get("status") or res.json()["data"]["status"] != "success":
        raise HTTPException(status_code=402, detail="Payment verification failed.")

    if res.json()["data"]["amount"] < 1000:
        raise HTTPException(status_code=402, detail="Insufficient payment amount.")

    ai_client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"Create a South African Jobjack profile, CV document checklist, 30 challenging multiple-choice quiz questions, and 10 video interview Q&As for {full_name} applying for {target_role} with experience in {experience} speaking {languages}. Return ONLY valid JSON with keys: about_me, work_duties, top_skills (list), cv_tips (object with required_documents, recruiter_keywords, profile_tip), practice_quiz (30 items with question, options, correct_index, explanation), video_questions (10 items with question, sample_answer)."
    response = ai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt, config=types.GenerateContentConfig(response_mime_type="application/json"))
    return JSONResponse(content=json.loads(response.text))
