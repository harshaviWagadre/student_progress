# AI Student Success Assistant

A beginner-friendly Streamlit dashboard for course registration, manually tracked learning progress, follow-up suggestions, and certificate status. Student records are saved locally in `students.csv`.

## Run in VS Code

1. Open this folder in VS Code and open **Terminal → New Terminal**.
2. Create and activate a virtual environment.

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   Windows PowerShell:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install packages with `python -m pip install -r requirements.txt`.
4. Start the dashboard with `streamlit run app.py`.
5. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Optional Gemini answers

The Learning Assistant works without an API key using local, question-aware study guidance. To enable Gemini, install the optional SDK with `python -m pip install google-genai`, then set `GEMINI_API_KEY` in the terminal before starting Streamlit.

macOS/Linux:
```bash
export GEMINI_API_KEY="your-api-key"
streamlit run app.py
```

PowerShell:
```powershell
$env:GEMINI_API_KEY = "your-api-key"
streamlit run app.py
```

Chat history is maintained per selected student in the current browser session. If Gemini is unavailable, the app uses its local study coach.

## Demo flow

- Open **Dashboard** to see the sample students and summary cards.
- Use **Register student** to add a learner.
- In **Analytics**, select a learner and save a progress percentage. Saving 100% marks the course completed.
- Review low-progress or inactive learners in **Engagement**.
- Open **Certificates** to see eligibility and follow the course provider link to check actual certificate availability.
- Open **Team** for project profile cards and **Settings** to adjust follow-up thresholds or download the student CSV.
- Switch between Light, Dark, and Rainbow appearances with the theme selector at the top of the sidebar. The selection remains active for the current session.

## Data and assumptions

Progress and last activity are entered manually. The default follow-up threshold is 30%, and Settings lets you change it. “Eligible” means the entered progress is 100%; the course provider decides and issues real certificates. Course links are public learning resources. There is no Skill for All integration.

## Sample output

With the included sample CSV, the dashboard displays its current student count, active learners, completed courses, and average progress. Engagement highlights learners below the selected progress threshold or inactive for more than 14 days.

## Manual test cases

1. Launch the app and confirm the dashboard displays the four sample records.
2. Register a new name, valid email, phone, and course. Confirm it appears in the dashboard and CSV.
3. Try the same email again and confirm registration is rejected.
4. Enter an invalid email and confirm validation is shown.
5. Set a learner's progress to 100% in Analytics. Confirm status becomes Completed and Certificates shows eligibility.
6. Set a learner's progress to 10%. Confirm Engagement suggests a follow-up.
7. Restart the app and confirm records persist in `students.csv`.
