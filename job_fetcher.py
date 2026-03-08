import requests
import pandas as pd
import re
from datetime import datetime

API_KEY = "a1ba3a12c4msh554cd4c96c4b50cp1b3c49jsn27db84624118"

url = "https://jsearch.p.rapidapi.com/search"

headers = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
}

# -------------------------
# EXPERIENCE EXTRACTION
# -------------------------

def extract_experience(description):

    if not description:
        return "Not specified"

    text = description.lower()

    # capture many formats
    patterns = [
        r'\d+\+?\s*(?:-|to)?\s*\d*\s*(?:year|years|yr|yrs)',
        r'(?:minimum|min|at least)\s*\d+\s*(?:year|years|yr|yrs)'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return "Not specified"


# -------------------------
# SEARCH PARAMETERS
# -------------------------

search_queries = [
    "SOC Analyst",
    "Cyber Security Analyst",
    "Security Operations Center Analyst",
    "SIEM Engineer",
    "Detection Engineer",
    "Threat Analyst",
    "Incident Response Analyst",
    "Blue Team Analyst",
    "Security Monitoring Analyst",
    "Cyber Defense Analyst"
]

locations = [
    "Pune",
    "Mumbai",
    "Navi Mumbai"
]

all_jobs = []
seen_links = set()

# -------------------------
# FETCH JOBS
# -------------------------

for query in search_queries:
    for location in locations:

        print(f"Searching: {query} in {location}")

        querystring = {
            "query": query,
            "location": location,
            "page": "1",
            "num_pages": "1"
        }

        response = requests.get(url, headers=headers, params=querystring)

        data = response.json()

        if "data" not in data:
            print("API error:", data)
            continue

        for job in data["data"]:

            apply_link = job.get("job_apply_link")

            # Remove duplicates
            if apply_link in seen_links:
                continue

            seen_links.add(apply_link)

            title = job.get("job_title", "")
            description = job.get("job_description", "")

            # Extract experience requirement
            experience = extract_experience(description)

            # Keyword filtering using CV skills
            keywords = [
                "soc",
                "security",
                "cyber",
                "siem",
                "threat",
                "incident",
                "detection",
                "blue team",
                "defender",
                "sentinel"
            ]

            text = (title + " " + description).lower()

            if not any(k in text for k in keywords):
                continue

            job_info = {
                "Title": title,
                "Company": job.get("employer_name"),
                "Location": job.get("job_location"),
                "Posted": job.get("job_posted_at"),
                "Experience Needed": experience,
                "Remote": job.get("job_is_remote"),
                "Publisher": job.get("job_publisher"),
                "Job Description": description[:1200],  # trimmed so Excel doesn't explode
                "Apply Link": apply_link
            }

            all_jobs.append(job_info)

# -------------------------
# CREATE DATAFRAME
# -------------------------

df = pd.DataFrame(all_jobs)

# Sort by most recent jobs
if "Posted" in df.columns:
    df = df.sort_values(by="Posted", ascending=True)

# -------------------------
# SAVE EXCEL
# -------------------------

filename = f"cybersecurity_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
df.to_excel(filename, index=False)

print("Saved to:", filename)
print("\nFinished.")
print(f"Total relevant jobs found: {len(df)}")