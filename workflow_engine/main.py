from database import initialize_database, seed_workflow
from event_repository import create_event_table
from engine.engine import run_engine
from engine.executor import process_event
import argparse

def main():
    parser = argparse.ArgumentParser(description="NYC 311 workflow demo")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    initialize_database()
    seed_workflow()
    create_event_table()
    run_engine()
    if args.demo:
        process_event({"event_type": "pothole", "borough": "Manhattan",
                       "grid_location": "H11", "size": 4, "quantity": 2})

if __name__ == "__main__":
    main()
