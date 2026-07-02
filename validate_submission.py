import argparse
import csv
import sys
import re

def main():
    parser = argparse.ArgumentParser(description="Validate Submission CSV")
    parser.add_argument("csv_path", help="Path to submission.csv")
    parser.add_argument("--expected-rows", type=int, help="Expected number of candidates")
    args = parser.parse_args()
    
    expected_header = ["candidate_id", "rank", "score", "reasoning"]
    
    try:
        with open(args.csv_path, 'r') as f:
            reader = csv.reader(f)
            header = next(reader)
            
            if header != expected_header:
                print(f"Error: Header mismatch. Expected {expected_header}, got {header}")
                sys.exit(1)
                
            rows = list(reader)
            
            if args.expected_rows and len(rows) != args.expected_rows:
                print(f"Error: Expected {args.expected_rows} rows, got {len(rows)}")
                sys.exit(1)
                
            seen_ids = set()
            seen_ranks = set()
            prev_score = float('inf')
            
            for row_idx, row in enumerate(rows):
                if len(row) != 4:
                    print(f"Error: Row {row_idx+2} does not have exactly 4 columns.")
                    sys.exit(1)
                    
                cid, rank, score, reasoning = row
                
                # Check candidate_id format
                if not re.match(r"^CAND_\d{7}$", cid):
                    print(f"Error: Invalid candidate_id format at row {row_idx+2}: {cid}")
                    sys.exit(1)
                    
                if cid in seen_ids:
                    print(f"Error: Duplicate candidate_id at row {row_idx+2}: {cid}")
                    sys.exit(1)
                seen_ids.add(cid)
                
                # Check rank
                try:
                    rank_int = int(rank)
                except ValueError:
                    print(f"Error: Rank is not an integer at row {row_idx+2}: {rank}")
                    sys.exit(1)
                    
                if rank_int in seen_ranks:
                    print(f"Error: Duplicate rank at row {row_idx+2}: {rank_int}")
                    sys.exit(1)
                seen_ranks.add(rank_int)
                
                # Check score
                try:
                    score_float = float(score)
                except ValueError:
                    print(f"Error: Score is not a number at row {row_idx+2}: {score}")
                    sys.exit(1)
                    
                if score_float > prev_score:
                    print(f"Error: Scores are not non-increasing. Row {row_idx+2} score {score_float} > previous score {prev_score}")
                    sys.exit(1)
                prev_score = score_float
                
        print("Validation Passed!")
        
    except FileNotFoundError:
        print(f"Error: File not found: {args.csv_path}")
        sys.exit(1)

if __name__ == "__main__":
    main()
