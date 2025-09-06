import requests
import pandas as pd
from sentence_transformers import SentenceTransformer, util
from xml.etree import ElementTree as ET

# ----------------------------
# O*NET API Authentication
# ----------------------------
USERNAME = "techsite"   # replace with your account
PASSWORD = "8259btv"

BASE_URL = "https://services.onetcenter.org/ws/online/occupations/"

# ----------------------------
# Hugging Face JobBERT
# ----------------------------
jobbert = SentenceTransformer("TechWolf/JobBERT-v3")

# ----------------------------
# Fetch ALL jobs from O*NET
# ----------------------------
def fetch_jobs():
    """
    Fetch all jobs from O*NET API and return as DataFrame with job_title and onet_code.
    """
    jobs = []
    url = BASE_URL
    while url:
        response = requests.get(url, auth=(USERNAME, PASSWORD))
        if response.status_code != 200:
            raise Exception(f"Error {response.status_code}: {response.text}")
        root = ET.fromstring(response.text)
        for occ in root.findall("occupation"):
            code = occ.find("code").text
            title = occ.find("title").text
            jobs.append({"job_title": title, "onet_code": code})
        # pagination: next link if available
        next_tag = root.find("link[@rel='next']")
        if next_tag is not None:
            url = next_tag.attrib["href"]
        else:
            url = None
    return pd.DataFrame(jobs)

# ----------------------------
# Dummy Automation Risk Mapping
# (replace with real dataset later)
# ----------------------------
def lookup_automation_risk(job_title):
    """
    Lookup automation risk for a given job title.
    Dummy mapping, replace with real data if available.
    """
    risk_map = {
        "Clerk": 0.8,
        "Data Scientist": 0.2,
        "Software Developer": 0.15,
        "Business Analyst": 0.25,
        "Project Manager": 0.1,
    }
    return risk_map.get(job_title, 0.5)  # default 0.5 if unknown

# ----------------------------
# Match jobs
# ----------------------------
def match_jobs(user_skills, jobs_df, top_n=5):
    """
    Match user skills to jobs using sentence embeddings.
    Returns top_n jobs with title, code, automation risk, and similarity score.
    """
    query = ", ".join(user_skills)
    query_emb = jobbert.encode(query, convert_to_tensor=True)
    job_titles = jobs_df["job_title"].tolist()
    job_embs = jobbert.encode(job_titles, convert_to_tensor=True)
    similarities = util.cos_sim(query_emb, job_embs)[0].cpu().numpy()
    sorted_indices = similarities.argsort()[::-1]
    results = []
    for idx in sorted_indices:
        job_title = jobs_df.loc[idx, "job_title"]
        results.append({
            "job_title": job_title,
            "onet_code": jobs_df.loc[idx, "onet_code"],
            "similarity": float(similarities[idx]),
            "automation_risk": lookup_automation_risk(job_title)
        })
    if top_n:
        results = results[:top_n]
    return results

# ----------------------------
# Main
# ----------------------------
if __name__ == "__main__":
    print("Fetching job database from O*NET...")
    jobs_df = fetch_jobs()
    print(f"Loaded {len(jobs_df)} jobs from O*NET.")

    # Example user input
    user_input = "Python, Excel, Data Visualization, Machine Learning"
    user_skills = [s.strip() for s in user_input.split(",")]

    print("\nMatching jobs...")
    recommendations = match_jobs(user_skills, jobs_df, top_n=10)

    print("\nRecommended Careers:")
    for rec in recommendations:
        print(f"{rec['job_title']} (Code: {rec['onet_code']}) | "
              f"Similarity: {rec['similarity']:.2f} | "
              f"Automation Risk: {rec['automation_risk']:.2f}")
