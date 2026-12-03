<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Jobjack Profile & Assessment Builder</title>
  <style>
    body {
      font-family: 'Segoe UI', Arial, sans-serif;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: #1e293b;
      margin: 0;
      padding: 20px;
      min-height: 100vh;
    }
    .container {
      max-width: 780px;
      margin: 0 auto;
      background: #ffffff;
      padding: 28px;
      border-radius: 14px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.35);
    }
    .badge {
      display: inline-block;
      background: #fef3c7;
      color: #92400e;
      font-weight: bold;
      font-size: 12px;
      padding: 4px 10px;
      border-radius: 20px;
      margin-bottom: 8px;
    }
    h1 { color: #0f172a; margin: 4px 0 8px 0; font-size: 26px; }
    .subtitle { color: #475569; margin-top: 0; font-size: 15px; }
    label { display: block; font-weight: bold; margin-top: 15px; color: #0f172a; }
    input, textarea {
      width: 100%;
      padding: 11px;
      margin-top: 6px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      box-sizing: border-box;
      font-size: 14px;
      background: #f8fafc;
    }
    input:focus, textarea:focus { outline: none; border-color: #d97706; background: #fff; }
    button {
      background: #d97706;
      color: #fff;
      border: none;
      padding: 15px 20px;
      font-size: 16px;
      font-weight: bold;
      border-radius: 8px;
      cursor: pointer;
      margin-top: 22px;
      width: 100%;
      transition: background 0.2s;
    }
    button:hover { background: #b45309; }
    .section {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      padding: 18px;
      border-radius: 10px;
      margin-top: 20px;
    }
    .section h3 { margin-top: 0; color: #0f172a; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }
    .copy-btn {
      background: #1e293b;
      width: auto;
      padding: 7px 14px;
      font-size: 12px;
      margin-top: 10px;
    }
    .copy-btn:hover { background: #334155; }
    .keyword-tag {
      display: inline-block;
      background: #e0f2fe;
      color: #0369a1;
      padding: 4px 10px;
      border-radius: 16px;
      font-size: 13px;
      font-weight: bold;
      margin: 4px 4px 0 0;
    }
    .quiz-option {
      display: block;
      margin: 8px 0;
      padding: 11px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      cursor: pointer;
      background: #fff;
      text-align: left;
      color: #1e293b;
      font-weight: normal;
      font-size: 14px;
    }
    .quiz-option:hover { background: #f1f5f9; }
    .explanation {
      display: none;
      margin-top: 8px;
      padding: 10px;
      background: #ecfdf5;
      border-left: 4px solid #059669;
      font-size: 13px;
      color: #065f46;
    }
    .video-card {
      background: #fff;
      border: 1px solid #e2e8f0;
      padding: 12px;
      border-radius: 8px;
      margin-bottom: 12px;
    }
    #results { display: none; margin-top: 25px; }
    #loading { display: none; text-align: center; font-weight: bold; color: #d97706; margin-top: 18px; }
    .support-bar {
      margin-top: 28px;
      padding-top: 16px;
      border-top: 1px solid #e2e8f0;
      text-align: center;
      font-size: 13px;
      color: #475569;
    }
    .whatsapp-btn {
      display: inline-block;
      background: #16a34a;
      color: #fff;
      text-decoration: none;
      padding: 8px 16px;
      border-radius: 20px;
      font-weight: bold;
      margin-top: 8px;
    }
    .whatsapp-btn:hover { background: #15803d; }
  </style>
</head>
<body>
  <div class="container">
    <span class="badge">SOUTH AFRICA JOBJACK PREP</span>
    <h1>Jobjack Profile & Assessment Helper</h1>
    <p class="subtitle">Get your recruiter-ready profile, CV document checklist, 30 challenging practice questions, and 10 video interview scripts.</p>

    <form id="profile-form" onsubmit="event.preventDefault(); startPayment();">
      <label for="email">Email Address</label>
      <input type="email" id="email" required placeholder="you@example.com" />

      <label for="full_name">Full Name</label>
      <input type="text" id="full_name" required placeholder="e.g. Thabo Mokoena" />

      <label for="target_role">Target Jobjack Role</label>
      <input type="text" id="target_role" required placeholder="e.g. Retail Cashier, General Worker, Picker/Packer" />

      <label for="experience">Past Work, Hustles, or Volunteering</label>
      <textarea id="experience" rows="3" required placeholder="e.g. Helped at family spaza shop, stock counting, customer service"></textarea>

      <label for="languages">Languages Spoken</label>
      <input type="text" id="languages" required placeholder="e.g. English, isiZulu, Sesotho" />

      <button type="submit" id="unlock-btn">Unlock Full Profile, 30-Q Quiz & 10 Video Scripts (R20)</button>
    </form>

    <div id="loading">Verifying payment & building your 30-question test + profile... (takes ~15 seconds)</div>

    <div id="results">
      <div class="section">
        <h3>1. About Me (Copy & Paste into Jobjack)</h3>
        <p id="about-me-text" style="white-space: pre-line;"></p>
        <button class="copy-btn" onclick="copyText('about-me-text')">Copy About Me</button>
      </div>

      <div class="section">
        <h3>2. Work Duties & Experience</h3>
        <p id="work-duties-text" style="white-space: pre-line;"></p>
        <button class="copy-btn" onclick="copyText('work-duties-text')">Copy Work Duties</button>
      </div>

      <div class="section">
        <h3>3. Top Skills</h3>
        <ul id="skills-list"></ul>
      </div>

      <div class="section">
        <h3>4. Custom Jobjack CV, Documents & Recruiter Keywords</h3>
        <p id="profile-tip-text" style="font-weight: bold; color: #0f172a;"></p>
        <p><strong>Documents to Upload on Jobjack:</strong></p>
        <ul id="docs-list"></ul>
        <p><strong>Keywords Recruiters Filter For:</strong></p>
        <div id="keywords-container"></div>
      </div>

      <div class="section">
        <h3>5. Jobjack 30-Question Challenging Practice Assessment</h3>
        <p style="font-size: 13px; color: #475569;">Click an option on each question to check your answer and see the recruiter explanation.</p>
        <div id="quiz-container"></div>
      </div>

      <div class="section">
        <h3>6. 10 Video Interview Practice Questions & 30-Second Scripts</h3>
        <div id="video-container"></div>
      </div>
    </div>

    <div class="support-bar">
      <div>Need help with your payment or profile? Contact us: <strong>{{ support_email }}</strong></div>
      <a class="whatsapp-btn" href="https://wa.me{{ support_whatsapp }}?text=Hi%2C%20I%20need%20help%20with%20my%20Jobjack%20Helper%20profile" target="_blank">
        Chat on WhatsApp Support
      </a>
    </div>
  </div>

  <script>
    window.addEventListener("DOMContentLoaded", () => {
      const params = new URLSearchParams(window.location.search);
      const reference = params.get("reference") || params.get("trxref");
      const savedData = localStorage.getItem("jj_pending_profile");

      if (reference && savedData) {
        const parsed = JSON.parse(savedData);
        document.getElementById("email").value = parsed.email;
        document.getElementById("full_name").value = parsed.full_name;
        document.getElementById("target_role").value = parsed.target_role;
        document.getElementById("experience").value = parsed.experience;
        document.getElementById("languages").value = parsed.languages;
        localStorage.removeItem("jj_pending_profile");
        window.history.replaceState({}, document.title, "/");
        generateProfile(reference);
      }
    });

    async function startPayment() {
      const payload = {
        email: document.getElementById("email").value,
        full_name: document.getElementById("full_name").value,
        target_role: document.getElementById("target_role").value,
        experience: document.getElementById("experience").value,
        languages: document.getElementById("languages").value
      };

      localStorage.setItem("jj_pending_profile", JSON.stringify(payload));
      document.getElementById("unlock-btn").disabled = true;
      document.getElementById("unlock-btn").innerText = "Redirecting to Paystack...";

      try {
        const formData = new FormData();
        formData.append("email", payload.email);

        const res = await fetch("/initialize-payment", { method: "POST", body: formData });
        const data = await res.json();

        if (!res.ok) throw new Error(data.detail || "Payment initialization failed.");

        if (data.demo) {
          generateProfile(data.reference);
        } else {
          window.location.href = data.authorization_url;
        }
      } catch (err) {
        alert("Error: " + err.message);
        document.getElementById("unlock-btn").disabled = false;
        document.getElementById("unlock-btn").innerText = "Unlock Full Profile, 30-Q Quiz & 10 Video Scripts (R20)";
      }
    }

    async function generateProfile(reference) {
      document.getElementById("loading").style.display = "block";
      document.getElementById("unlock-btn").disabled = true;

      const formData = new FormData();
      formData.append("email", document.getElementById("email").value);
      formData.append("full_name", document.getElementById("full_name").value);
      formData.append("target_role", document.getElementById("target_role").value);
      formData.append("experience", document.getElementById("experience").value);
      formData.append("languages", document.getElementById("languages").value);
      formData.append("reference", reference);

      try {
        const res = await fetch("/generate-profile", { method: "POST", body: formData });
