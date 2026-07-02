class EvidenceRanker:
    def __init__(self):
        self.target_keywords = [
            "faiss", "milvus", "qdrant", "pinecone", "weaviate", "elasticsearch", "opensearch",
            "semantic search", "vector search", "retrieval", "ranking", "recommendation",
            "ndcg", "mrr", "map", "a/b testing", "offline evaluation"
        ]
        self.ownership_keywords = [
            "owned", "shipped", "led", "designed", "built", "architected", "mentored"
        ]
        self.locations = ["bangalore", "pune", "noida", "hyderabad", "mumbai", "gurgaon"]

    def score_candidate(self, candidate):
        profile = candidate.get("profile", {})
        roles = candidate.get("career_history", [])
        skills = candidate.get("skills", [])
        signals = candidate.get("redrob_signals", {})
        
        breakdown = {
            "job_evidence": 0,
            "career_fit": 0,
            "skill_trust": 0,
            "behavioral": 0,
            "logistics": 0,
            "risk_penalty": 0
        }
        positives = []
        concerns = []

        # 1. Job Evidence
        evidence_count = 0
        for role in roles:
            desc = role.get("description", "").lower()
            for kw in self.target_keywords:
                if kw in desc:
                    evidence_count += 1
        
        if evidence_count > 0:
            breakdown["job_evidence"] = min(evidence_count * 15, 60)
            positives.append(f"Strong evidence of search/ranking tech in career history ({evidence_count} mentions).")
        else:
            concerns.append("No explicit evidence of vector DBs or search/ranking in past roles.")

        # 2. Career Fit
        yoe = profile.get("years_of_experience", 0)
        if 5 <= yoe <= 9:
            breakdown["career_fit"] += 30
            positives.append("Years of experience (5-9) perfectly matches the target.")
        elif yoe > 9:
            breakdown["career_fit"] += 15
            positives.append(f"Very experienced ({yoe} years), might be overqualified for target range.")
        else:
            concerns.append(f"Years of experience ({yoe}) is below the 5-9 year target.")

        if "Product" in profile.get("current_industry", "") or "Technology" in profile.get("current_industry", ""):
            breakdown["career_fit"] += 15
            positives.append("Current experience is in a Product/Technology company.")
        elif "Service" in profile.get("current_industry", ""):
            concerns.append("Current background is primarily IT Services, ensure product mindset.")

        # 3. Skill Trust
        expert_skills = 0
        honeypot_triggered = False
        for skill in skills:
            prof = skill.get("proficiency", "")
            duration = skill.get("duration_months", 0)
            
            if prof == "Expert" or prof == "Advanced":
                expert_skills += 1
                if duration < 12:
                    honeypot_triggered = True
                elif duration > 36:
                    breakdown["skill_trust"] += 5
        
        if signals.get("skill_assessment_scores"):
            breakdown["skill_trust"] += 10
            positives.append("Has validated skills through assessments.")

        if honeypot_triggered:
            breakdown["risk_penalty"] -= 50
            concerns.append("WARNING: Claims Expert/Advanced skills with very low duration (< 1 year).")

        # 4. Behavioral
        ownership_count = 0
        for role in roles:
            desc = role.get("description", "").lower()
            for kw in self.ownership_keywords:
                if kw in desc:
                    ownership_count += 1
        
        if ownership_count > 0:
            breakdown["behavioral"] = min(ownership_count * 5, 20)
            positives.append("Uses strong ownership language (shipped, led, architected).")

        # 5. Logistics
        if signals.get("open_to_work_flag"):
            breakdown["logistics"] += 10
            positives.append("Actively open to work.")
        else:
            concerns.append("Not explicitly open to work.")
            
        rr_rate = signals.get("recruiter_response_rate", 0)
        if rr_rate > 70:
            breakdown["logistics"] += 15
            positives.append("Highly responsive to recruiters.")
        elif rr_rate < 30:
            breakdown["risk_penalty"] -= 15
            concerns.append("Low recruiter response rate.")

        notice_period = signals.get("notice_period_days", 90)
        if notice_period <= 30:
            breakdown["logistics"] += 10
            positives.append(f"Good notice period ({notice_period} days).")
        elif notice_period >= 90:
            breakdown["risk_penalty"] -= 10
            concerns.append("Long notice period (90+ days).")

        loc = profile.get("location", "").lower()
        if any(target_loc in loc for target_loc in self.locations) or signals.get("willing_to_relocate"):
            breakdown["logistics"] += 10
            positives.append("Location match or willing to relocate.")

        # More Risk Penalties
        # Keyword stuffing
        if expert_skills >= 3 and evidence_count == 0:
            breakdown["risk_penalty"] -= 40
            concerns.append("High risk of keyword stuffing: lists expert skills but no career evidence.")
            
        # Research only
        if "Academia" in profile.get("current_industry", "") and evidence_count == 0:
            breakdown["risk_penalty"] -= 20
            concerns.append("Research-only profile without production deployment evidence.")

        total_score = sum(breakdown.values())
        
        # Reasoning generation
        reasoning = f"{profile.get('current_title')} at {profile.get('current_company')} with {yoe} YOE. "
        if positives:
            reasoning += positives[0] + " "
        if concerns:
            reasoning += concerns[0]

        # Interview Question
        interview_question = "Can you describe a challenging technical problem you solved recently?"
        if evidence_count > 0:
            interview_question = "Can you walk me through the architecture of the semantic search or ranking system you built? What vector DB did you choose and why, and how did you measure relevance (e.g., NDCG)?"
        elif honeypot_triggered:
            interview_question = "You've listed Expert proficiency in some technologies with relatively short duration. Could you explain the depth of your hands-on experience in production with those?"

        return {
            "candidate_id": candidate["candidate_id"],
            "name": profile.get("anonymized_name"),
            "title": profile.get("current_title"),
            "location": profile.get("location"),
            "score": total_score,
            "score_breakdown": breakdown,
            "positives": positives,
            "concerns": concerns,
            "reasoning": reasoning.strip(),
            "interview_question": interview_question
        }
