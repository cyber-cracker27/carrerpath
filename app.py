from flask import Flask, render_template, request
import pandas as pd
from utils.job_matcher import match_jobs, fetch_jobs

app = Flask(__name__)

# Load jobs database once at startup
try:
    jobs_df = fetch_jobs()
except Exception as e:
    print(f"Error loading jobs database: {e}")
    jobs_df = pd.DataFrame(columns=["job_title", "onet_code"])

@app.route("/health")
def health():
    return "OK", 200

@app.route("/", methods=["GET", "POST"])
def home():
    if jobs_df.empty:
        return "<h2>Loading job database. Please try again later.</h2>", 503

    if request.method == "POST":
        # Clean and split skills input
        skills = [s.strip() for s in request.form.get("skills", "").split(",") if s.strip()]
        recommendations = match_jobs(skills, jobs_df)
        # Pass recommendations to template
        return render_template("results.html", skills=skills, jobs=recommendations)
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
