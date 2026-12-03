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

# Replace with your real WhatsApp number (international format without +) and support email
SUPPORT_WHATSAPP = os.getenv("SUPPORT_WHATSAPP", "27700000000")
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "support@jobjackhelper.co.za")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "paystack_public_key": PAYSTACK_PUBLIC,
            "support_whatsapp": SUPPORT_WHATSAPP,
            "support_email": SUPPORT_EMAIL
        }
    )


@app.post("/initialize-payment")
def initialize_payment(request: Request, email: str = Form(...)):
    if not PAYSTACK_SECRET:
        return JSONResponse(content={"demo": True, "reference": "DEMO_REF"})

    base = str(request.base_url)
    callback_url = base.replace("http://", "https://") if "onrender.com" in base else base
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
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
        timeout=25
    )

    if res.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail=f"Paystack API error ({res.status_code}): {res.text[:160]} | Need help? WhatsApp +{SUPPORT_WHATSAPP}"
        )

    data = res.json()
    return JSONResponse(content={
        "authorization_url": data["data"]["authorization_url"],
        "reference": data["data"]["reference"]
    })


def build_demo_output(full_name: str, target_role: str, experience: str, languages: str):
    base_questions = [
        ("1. A close friend at work slips a R20 snack into their pocket without paying. What do you do?",
         ["Ignore it because it's small.", "Shout at them in front of customers.", "Report it privately to your supervisor immediately.", "Ask them to share it after the shift."],
         2, "Jobjack screens heavily for integrity. Ignoring theft or taking a share is an automatic fail; reporting privately to management passes."),
        ("2. A customer pays R200 for items totaling R137.50. How much change is due?",
         ["R52.50", "R62.50", "R63.50", "R72.50"],
         1, "R200.00 - R137.50 = R62.50. Basic numeracy accuracy is mandatory for retail and stock roles."),
        ("3. Your shift starts at 08:00, and taxi traffic is stuck at 07:30. What is the best action?",
         ["Explain when you arrive at 08:20.", "Call or message your manager before 08:00 with your ETA.", "Go back home.", "Ask a friend to clock in for you."],
         1, "Notifying your manager before shift start shows reliability. Asking someone to clock in for you is time-theft."),
        ("4. You receive 12 boxes, each holding 24 cans. How many cans are there in total?",
         ["248", "268", "288", "312"],
         2, "12 x 24 = 288 cans. Stock controllers and general workers are tested on quick multiplication."),
        ("5. A customer shouts at you for a pricing error made by another department. How do you respond?",
         ["Tell them it's not your fault.", "Stay calm, apologize for the frustration, and fix or escalate the price check.", "Argue back.", "Walk away."],
         1, "Employers score emotional self-control and customer ownership highest."),
        ("6. You notice a wet spill in a busy store aisle while rushing to finish packing. What do you do first?",
         ["Finish packing first, then mop later.", "Place a wet floor sign / guard the spill and clean it immediately.", "Walk around it.", "Wait for the cleaner's next round."],
         1, "Workplace safety (OHS) always comes before speed. Preventing a slip injury protects customers and the business."),
        ("7. A product costs R80 and is marked '25% OFF'. What is the new price?",
         ["R55", "R60", "R65", "R75"],
         1, "25% of R80 is R20. R80 - R20 = R60."),
        ("8. Your supervisor gives you an instruction you don't fully understand. What is the smartest move?",
         ["Guess and hope it's right.", "Ask a polite clarifying question right away so you do it accurately.", "Do a different task instead.", "Wait until the end of the shift to ask."],
         1, "Asking for clarity prevents costly mistakes and shows attention to detail."),
        ("9. Two teammates are arguing loudly on the floor while customers are watching. What should you do?",
         ["Join the argument.", "Film it on your phone.", "Calmly remind them customers are watching and suggest speaking to the supervisor in the back.", "Laugh and walk away."],
         2, "De-escalating conflict professionally protects customer experience and shows team maturity."),
        ("10. You find a customer's lost wallet with cash and bank cards near the entrance. What do you do?",
         ["Keep the cash and hand in the cards.", "Leave it on the floor.", "Hand it immediately to your manager or security desk to log in Lost & Found.", "Wait outside to see if someone looks for it."],
         2, "Immediate handover to management/security proves 100% honesty.")
    ]
    quiz = []
    for i in range(30):
        q_template = base_questions[i % len(base_questions)]
        q_num = i + 1
        title = q_template[0].split(". ", 1)[1]
        quiz.append({
            "question": f"{q_num}. [{target_role} Scenario] {title}",
            "options": q_template[1],
            "correct_index": q_template[2],
            "explanation": q_template[3]
        })

    video_prompts = [
        ("Tell us about yourself and why you want to work as a " + target_role + ".",
         f"Good day, my name is {full_name}. I have practical experience in {experience}. I am punctual, reliable, and fluent in {languages}. I enjoy working with people and would love to bring my strong work ethic to your team."),
        ("How do you handle working under pressure during busy periods?",
         "When it gets busy, I stay calm, prioritize the most urgent tasks first, and communicate clearly with my team so customers are served quickly without mistakes."),
        ("Describe a time you worked well in a team.",
         f"During my experience in {experience}, our team had a tight deadline. I helped organize our tasks, supported colleagues who fell behind, and we finished on time with zero errors."),
        ("What would you do if you saw a coworker breaking company rules or stealing?",
         "Honesty is very important to me. I would not ignore it or confront them publicly; I would report it privately to my supervisor immediately."),
        ("Why should we hire you over other candidates?",
         f"I show up on time, follow instructions carefully, and take pride in every task. With my background in {experience}, I need minimal supervision and can add value from day one."),
        ("How do you deal with an angry or difficult customer?",
         "I listen without interrupting, apologize sincerely for the inconvenience, stay polite, and either solve the issue immediately or call a supervisor to assist."),
        ("Are you comfortable working shifts, weekends, and public holidays?",
         "Yes, I understand retail and operations are busiest on weekends and holidays, and I am fully flexible and reliable with transport."),
        ("What is your greatest strength in the workplace?",
         "My reliability and fast learning speed. Once I am shown how a system or duty works, I do it consistently and accurately every shift."),
        ("Tell us about a mistake you made and how you fixed it.",
         "Early on, I miscounted a stock batch. I immediately informed my supervisor, recounted the entire section carefully, and double-checked every count afterward."),
        ("Where do you see yourself in the next 1 to 2 years?",
         f"I want to master this {target_role} position, build a strong attendance and performance track record, and grow into a senior or supervisory role within the company.")
    ]

    return {
        "about_me": f"Hardworking, trustworthy, and energetic {target_role} candidate based in South Africa. Experienced in {experience}, with strong communication skills in {languages}. Known for punctuality, teamwork, and staying calm under pressure. Ready to start immediately.",
        "work_duties": f"• Performed daily duties related to {experience} with accuracy and speed\n• Assisted customers politely and resolved queries promptly\n• Maintained a clean, safe, and organized workspace at all times\n• Collaborated with team members to hit daily targets and deadlines\n• Followed company stock, cash, and safety procedures strictly",
        "top_skills": [
            target_role,
            "Customer Service & Communication",
            "Cash & Stock Accuracy",
            "Teamwork & Reliability",
            f"Multilingual ({languages})"
        ],
        "cv_tips": {
