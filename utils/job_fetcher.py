import os
import requests
from requests.auth import HTTPBasicAuth
from xml.etree import ElementTree as ET

USERNAME = os.getenv("ONET_USERNAME", "techsite")
PASSWORD = os.getenv("ONET_PASSWORD", "8259btv")

def fetch_job_info(job_code):
    """
    Fetch job details (title, skills) from O*NET API
    """
    url = f"https://services.onetcenter.org/ws/online/occupations/{job_code}/details/skills"
    try:
        response = requests.get(url, auth=HTTPBasicAuth(USERNAME, PASSWORD))
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching job info: {e}")
        return None

def fetch_job_list():
    """
    Fetch a list of jobs from O*NET API.
    Returns a list of dicts with job code and title.
    """
    url = "https://services.onetcenter.org/ws/online/occupations/"
    try:
        response = requests.get(url, auth=(USERNAME, PASSWORD))
        response.raise_for_status()
        jobs = []
        root = ET.fromstring(response.text)
        for occ in root.findall("occupation"):
            code = occ.find("code").text
            title = occ.find("title").text
            jobs.append({
                "code": code,
                "title": title
            })
        return jobs
    except Exception as e:
        print(f"Error fetching job list: {e}")
        return []


