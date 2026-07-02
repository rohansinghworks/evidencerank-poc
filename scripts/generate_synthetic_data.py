import json
import random
import os
import uuid
from datetime import datetime, timedelta

NUM_CANDIDATES = 150

def generate_id():
    return f"CAND_{str(uuid.uuid4().int)[:7]}"

def random_date(start, end):
    return start + timedelta(days=random.randint(0, int((end - start).days)))

def create_candidate(archetype):
    cid = generate_id()
    
    # Base defaults
    skills = []
    roles = []
    signals = {
        "profile_completeness_score": random.randint(70, 100),
        "signup_date": random_date(datetime(2018, 1, 1), datetime(2023, 1, 1)).strftime("%Y-%m-%d"),
        "last_active_date": random_date(datetime.now() - timedelta(days=60), datetime.now()).strftime("%Y-%m-%d"),
        "open_to_work_flag": random.choice([True, False]),
        "profile_views_received_30d": random.randint(5, 50),
        "applications_submitted_30d": random.randint(0, 10),
        "recruiter_response_rate": random.randint(20, 80),
        "avg_response_time_hours": random.randint(2, 72),
        "skill_assessment_scores": {},
        "connection_count": random.randint(100, 500),
        "endorsements_received": random.randint(5, 30),
        "notice_period_days": random.choice([15, 30, 60, 90]),
        "expected_salary_range_inr_lpa": f"{random.randint(20, 40)}-{random.randint(40, 60)}",
        "preferred_work_mode": random.choice(["Remote", "Hybrid", "On-site"]),
        "willing_to_relocate": random.choice([True, False]),
        "github_activity_score": random.randint(20, 80),
        "search_appearance_30d": random.randint(10, 100),
        "saved_by_recruiters_30d": random.randint(0, 5),
        "interview_completion_rate": random.randint(60, 100),
        "offer_acceptance_rate": random.randint(50, 100),
        "verified_email": True,
        "verified_phone": True,
        "linkedin_connected": True
    }
    
    location = random.choice(["Bangalore", "Pune", "Hyderabad", "Noida", "Mumbai", "Gurgaon", "Chennai"])
    country = "India"
    
    if archetype == "strong_match":
        yoe = random.randint(5, 9)
        title = "Senior AI Engineer"
        company = "Redrob AI (Synthetic)"
        company_size = "100-500"
        industry = "Technology / Product"
        roles = [
            {
                "company": "TopTech Product Co",
                "title": "Senior Machine Learning Engineer",
                "start_date": "2020-01-01",
                "end_date": "Present",
                "duration_months": 48,
                "is_current": True,
                "industry": "Product",
                "company_size": "500-1000",
                "description": "Architected and shipped hybrid search retrieval systems using FAISS and Milvus. Led a team of 3 to improve NDCG by 15%. Owned the entire embedding pipeline."
            },
            {
                "company": "Startup Inc",
                "title": "Software Engineer (AI)",
                "start_date": "2016-01-01",
                "end_date": "2019-12-31",
                "duration_months": 48,
                "is_current": False,
                "industry": "Product",
                "company_size": "50-100",
                "description": "Built recommendation pipelines using Python, Elasticsearch, and Redis."
            }
        ]
        skills = [
            {"name": "Python", "proficiency": "Expert", "endorsements": 45, "duration_months": 96},
            {"name": "FAISS", "proficiency": "Advanced", "endorsements": 20, "duration_months": 48},
            {"name": "Milvus", "proficiency": "Advanced", "endorsements": 15, "duration_months": 36},
            {"name": "Semantic Search", "proficiency": "Expert", "endorsements": 30, "duration_months": 48},
            {"name": "System Design", "proficiency": "Advanced", "endorsements": 10, "duration_months": 60}
        ]
        signals["open_to_work_flag"] = True
        signals["recruiter_response_rate"] = random.randint(85, 100)
        signals["notice_period_days"] = random.choice([15, 30])
        signals["skill_assessment_scores"] = {"Python": 95, "Machine Learning": 92}
        signals["github_activity_score"] = random.randint(80, 100)
        signals["saved_by_recruiters_30d"] = random.randint(5, 15)

    elif archetype == "unavailable_strong":
        # Similar to strong match but bad signals
        yoe = random.randint(6, 10)
        title = "Lead AI Engineer"
        company = "MegaCorp AI"
        company_size = "10000+"
        industry = "Technology / Product"
        roles = [
             {
                "company": "MegaCorp AI",
                "title": "Lead AI Engineer",
                "start_date": "2018-01-01",
                "end_date": "Present",
                "duration_months": 72,
                "is_current": True,
                "industry": "Product",
                "company_size": "10000+",
                "description": "Designed high-scale semantic search. Shipped Pinecone integration. Evaluated models using MAP and MRR."
            }
        ]
        skills = [
            {"name": "Python", "proficiency": "Expert", "endorsements": 55, "duration_months": 80},
            {"name": "Pinecone", "proficiency": "Expert", "endorsements": 40, "duration_months": 48},
        ]
        signals["open_to_work_flag"] = False
        signals["last_active_date"] = "2023-01-01" # Inactive
        signals["recruiter_response_rate"] = 5
        signals["notice_period_days"] = 90
        signals["willing_to_relocate"] = False

    elif archetype == "keyword_stuffer":
        yoe = 7
        title = "IT Manager"
        company = "Global IT Services Ltd"
        company_size = "10000+"
        industry = "IT Services"
        roles = [
            {
                "company": "Global IT Services Ltd",
                "title": "IT Manager",
                "start_date": "2018-01-01",
                "end_date": "Present",
                "duration_months": 72,
                "is_current": True,
                "industry": "IT Services",
                "company_size": "10000+",
                "description": "Managed IT tickets and CRM operations for clients. Coordinated with vendors."
            }
        ]
        # High skills, no evidence in roles
        skills = [
            {"name": "Python", "proficiency": "Expert", "endorsements": 2, "duration_months": 84},
            {"name": "FAISS", "proficiency": "Expert", "endorsements": 0, "duration_months": 84},
            {"name": "Milvus", "proficiency": "Expert", "endorsements": 0, "duration_months": 84},
            {"name": "Artificial Intelligence", "proficiency": "Expert", "endorsements": 5, "duration_months": 84},
            {"name": "Machine Learning", "proficiency": "Expert", "endorsements": 1, "duration_months": 84},
        ]

    elif archetype == "honeypot":
        # Impossible claims
        yoe = 1
        title = "Junior Developer"
        company = "Startup"
        company_size = "1-10"
        industry = "Technology"
        roles = [
             {
                "company": "Startup",
                "title": "Junior Developer",
                "start_date": "2023-01-01",
                "end_date": "Present",
                "duration_months": 12,
                "is_current": True,
                "industry": "Technology",
                "company_size": "1-10",
                "description": "Fixed minor bugs in HTML."
            }
        ]
        skills = [
            {"name": "Python", "proficiency": "Expert", "endorsements": 100, "duration_months": 1},
            {"name": "Elasticsearch", "proficiency": "Expert", "endorsements": 50, "duration_months": 1},
            {"name": "Vector Search", "proficiency": "Expert", "endorsements": 90, "duration_months": 0},
            {"name": "System Architecture", "proficiency": "Expert", "endorsements": 200, "duration_months": 1},
        ]
    
    elif archetype == "research_only":
        yoe = 5
        title = "AI Researcher"
        company = "University Labs"
        company_size = "500-1000"
        industry = "Academia"
        roles = [
             {
                "company": "University Labs",
                "title": "Postdoc Researcher",
                "start_date": "2019-01-01",
                "end_date": "Present",
                "duration_months": 60,
                "is_current": True,
                "industry": "Academia",
                "company_size": "500-1000",
                "description": "Published 3 papers on theoretical limits of vector embeddings. No production deployment."
            }
        ]
        skills = [
            {"name": "Python", "proficiency": "Advanced", "endorsements": 20, "duration_months": 60},
            {"name": "PyTorch", "proficiency": "Expert", "endorsements": 30, "duration_months": 60},
            {"name": "Research", "proficiency": "Expert", "endorsements": 50, "duration_months": 60}
        ]
    
    else: # "adjacent_match" (e.g. good backend eng, some ML)
        yoe = 6
        title = "Backend Engineer"
        company = "E-Commerce Tech"
        company_size = "1000-5000"
        industry = "Product"
        roles = [
             {
                "company": "E-Commerce Tech",
                "title": "Backend Engineer",
                "start_date": "2018-01-01",
                "end_date": "Present",
                "duration_months": 72,
                "is_current": True,
                "industry": "Product",
                "company_size": "1000-5000",
                "description": "Built robust microservices in Python. Integrated Postgres and Redis. Optimized API latency."
            }
        ]
        skills = [
            {"name": "Python", "proficiency": "Advanced", "endorsements": 40, "duration_months": 72},
            {"name": "Microservices", "proficiency": "Advanced", "endorsements": 25, "duration_months": 60},
            {"name": "Postgres", "proficiency": "Advanced", "endorsements": 30, "duration_months": 60},
        ]
        signals["open_to_work_flag"] = True
        signals["recruiter_response_rate"] = 70

    profile = {
        "anonymized_name": f"Candidate {cid[-4:]}",
        "headline": f"{title} at {company}",
        "summary": f"Experienced professional with {yoe} years in the industry.",
        "location": location,
        "country": country,
        "years_of_experience": yoe,
        "current_title": title,
        "current_company": company,
        "current_company_size": company_size,
        "current_industry": industry
    }
    
    return {
        "candidate_id": cid,
        "profile": profile,
        "career_history": roles,
        "education": [], # Left empty for brevity in POC unless specifically needed
        "skills": skills,
        "certifications": [],
        "languages": [{"name": "English", "proficiency": "Fluent"}],
        "redrob_signals": signals,
        "archetype": archetype # Meta info for validation
    }

def main():
    os.makedirs('data', exist_ok=True)
    out_path = 'data/synthetic_candidates.jsonl'
    
    archetypes = [
        "strong_match", "strong_match", "strong_match", "strong_match", "strong_match",
        "unavailable_strong", "unavailable_strong",
        "keyword_stuffer", "keyword_stuffer", "keyword_stuffer",
        "honeypot", "honeypot",
        "research_only", "research_only",
        "adjacent_match", "adjacent_match", "adjacent_match", "adjacent_match"
    ]
    
    with open(out_path, 'w') as f:
        for _ in range(NUM_CANDIDATES):
            arch = random.choice(archetypes)
            cand = create_candidate(arch)
            f.write(json.dumps(cand) + '\n')
            
    print(f"Generated {NUM_CANDIDATES} synthetic candidates in {out_path}")

if __name__ == "__main__":
    main()
