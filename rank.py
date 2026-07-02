import argparse
import json
import csv
from evidencerank.ranker import EvidenceRanker

def main():
    parser = argparse.ArgumentParser(description="EvidenceRank CLI")
    parser.add_argument("--candidates", required=True, help="Path to synthetic_candidates.jsonl")
    parser.add_argument("--out", required=True, help="Path to output submission.csv")
    parser.add_argument("--report", required=True, help="Path to output top_candidates.json")
    parser.add_argument("--top-n", type=int, default=25, help="Number of top candidates to report")
    args = parser.parse_args()

    candidates = []
    with open(args.candidates, 'r') as f:
        for line in f:
            if line.strip():
                candidates.append(json.loads(line))
    
    ranker = EvidenceRanker()
    scored_candidates = []
    
    for cand in candidates:
        result = ranker.score_candidate(cand)
        scored_candidates.append(result)
        
    # Sort descending by score
    scored_candidates.sort(key=lambda x: x["score"], reverse=True)
    
    # Assign ranks
    for i, res in enumerate(scored_candidates):
        res["rank"] = i + 1
        
    top_candidates = scored_candidates[:args.top_n]
    
    # Write CSV
    with open(args.out, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for res in top_candidates:
            writer.writerow([res["candidate_id"], res["rank"], res["score"], res["reasoning"]])
            
    # Write JSON report
    with open(args.report, 'w') as f:
        json.dump(top_candidates, f, indent=2)
        
    print(f"Ranking complete. Top {args.top_n} saved to {args.out} and {args.report}")

if __name__ == "__main__":
    main()
