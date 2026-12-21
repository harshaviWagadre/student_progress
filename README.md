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

## Demo flow

- Open **Dashboard** to see the sample students and summary cards.
- Use **Register student** to add a learner.
- In **Analytics**, select a learner and save a progress percentage. Saving 100% marks the course completed.
- Review low-progress or inactive learners in **Engagement**.
- Open **Certificates** to see eligibility and follow the course provider link to check actual certificate availability.

## Data and assumptions

Progress and last activity are entered manually. A learner is suggested for follow-up when progress is below 30% or the recorded activity is over 14 days old. “Eligible” means the entered progress is 100%; the course provider decides and issues real certificates. Course links are public learning resources. There is no Skill for All integration and no Gemini API is configured.

## Sample output

With the included CSV, the dashboard shows 4 registered learners, 3 active learners, 1 completed course, and 1 learner at 100% progress. Engagement highlights learners below 30% or inactive for more than 14 days.

## Manual test cases

1. Launch the app and confirm the dashboard displays the four sample records.
2. Register a new name, valid email, phone, and course. Confirm it appears in the dashboard and CSV.
3. Try the same email again and confirm registration is rejected.
4. Enter an invalid email and confirm validation is shown.
5. Set a learner's progress to 100% in Analytics. Confirm status becomes Completed and Certificates shows eligibility.
6. Set a learner's progress to 10%. Confirm Engagement suggests a follow-up.
7. Restart the app and confirm records persist in `students.csv`.
