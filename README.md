# Jobjack Profile & Assessment Helper (South Africa)

An AI-powered web application built with **FastAPI**, **Google Gemini**, and **Paystack** to help South African job seekers build recruiter-ready Jobjack profiles, prepare for situational assessments, and practice one-way video interviews.

## Live Demo
- **Live App:** https://onrender.com

## Key Features
- **Recruiter-Ready Profile Generator:** Creates tailored *About Me*, *Work Duties & Experience*, and *Top Skills* sections ready to copy and paste into Jobjack.
- **CV & Document Checklist:** Lists required South African application documents (Certified ID, Matric/School Report, Proof of Address, Bank Confirmation) and recruiter filter keywords.
- **30-Question Situational & Numeracy Quiz:** Interactive practice assessment covering workplace integrity, customer service, safety, and cash/stock math with instant explanations.
- **10 Video Interview Scripts:** Role-specific interview questions with natural 30-second sample answers.
- **R20 ZAR Paystack Unlock:** Integrated Paystack checkout (`ZAR`) with automated server-side transaction verification.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, Requests
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Jinja2 Templates
- **AI Engine:** Google Gemini API (`gemini-2.5-flash`)
- **Payments:** Paystack API (`ZAR`)
- **Hosting:** Render Web Service

## Local Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables (`.env`):**
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   PAYSTACK_SECRET_KEY=your_paystack_secret_key
   PAYSTACK_PUBLIC_KEY=your_paystack_public_key
   SUPPORT_WHATSAPP=27700000000
   SUPPORT_EMAIL=support@yourdomain.co.za
   ```

3. **Run the development server:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8080 --reload
   ```
