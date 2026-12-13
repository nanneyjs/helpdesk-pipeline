"""Generate sample help desk files for the pipeline.

Writes files under data/landing/ for upload to the
/Volumes/workspace/helpdesk/raw_files volume.
"""
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)  # same "random" data every run, so results are repeatable
OUT = Path("data/landing")

TEAMS = [
    (1, "Service Desk", "A. Rivera", "true"),
    (2, "Network Ops", "E. Brooks", "true"),
    (3, "App Support", "C. Patel", "true"),
    (4, "Legacy Systems", "D. Moore", "false"),
]
FIRST = ["Alex", "Sam", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Drew", "Quinn"]
LAST = ["Smith", "Lee", "Garcia", "Nguyen", "Brown", "Khan", "Lopez", "Wilson", "Clark", "Young"]
DEPARTMENTS = ["Finance", "HR", "Sales", "Engineering", "Operations"]
SUBJECTS = ["VPN not connecting", "Password reset", "Laptop running slow", "Cannot access shared drive",
            "Printer offline", "Email not syncing", "New software request", "Monitor flickering"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
CHANNELS = ["portal", "email", "phone"]
CUTOFF = datetime(2026, 12, 6)  # events before this go in batch 1, the rest in batch 2


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def write_json_lines(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")  # one JSON object per line


def build_events():
    events = []
    for ticket_id in range(1001, 1031):
        t = datetime(2026, 12, 1, 8) + timedelta(hours=random.randint(0, 9 * 24))
        team_id = random.choice([1, 2, 3])
        ticket = {
            "ticket_id": ticket_id,
            "requester_id": random.randint(1, 10),
            "priority": random.choice(PRIORITIES),
            "subject": random.choice(SUBJECTS),
        }
        steps = [("created", "open", None), ("assigned", "open", team_id),
                 ("status_changed", "in_progress", team_id)]
        if random.random() < 0.8:  # most tickets get resolved, some stay open
            steps.append(("resolved", "resolved", team_id))
        for event_type, status, team in steps:
            events.append({**ticket, "event_type": event_type, "status": status,
                           "team_id": team, "event_ts": t.isoformat()})
            t += timedelta(hours=random.randint(1, 30))
    events.sort(key=lambda e: e["event_ts"])
    for n, event in enumerate(events, start=1):
        event["event_id"] = f"evt-{n:05d}"
    return events


def main():
    write_csv(OUT / "teams" / "teams.csv", ["team_id", "team_name", "manager", "is_active"], TEAMS)

    requesters = [(i, f"{FIRST[i - 1]} {LAST[i - 1]}", f"{FIRST[i - 1]}.{LAST[i - 1]}@example.com".lower(),
                   random.choice(DEPARTMENTS)) for i in range(1, 11)]
    write_csv(OUT / "requesters" / "requesters.csv", ["requester_id", "full_name", "email", "department"],
              requesters)

    events = build_events()
    batch1 = [e for e in events if datetime.fromisoformat(e["event_ts"]) < CUTOFF]
    batch2 = [e for e in events if datetime.fromisoformat(e["event_ts"]) >= CUTOFF]

    # Real data is messy. Plant a few problems for silver to catch in Module 6.
    batch1.append(dict(batch1[3]))                                    # exact duplicate event
    batch1.append({**batch1[5], "event_id": "evt-bad01", "ticket_id": None})          # missing ticket_id
    batch1.append({**batch1[7], "event_id": "evt-bad02", "event_ts": "not-a-date"})   # bad timestamp

    # Batch 2: the source system starts sending a new field, "channel".
    for event in batch2:
        event["channel"] = random.choice(CHANNELS)

    write_json_lines(OUT / "ticket_events" / "batch_001.json", batch1)
    write_json_lines(OUT / "ticket_events" / "batch_002.json", batch2)

    print(f"teams: {len(TEAMS)} rows, requesters: {len(requesters)} rows")
    print(f"batch_001.json: {len(batch1)} events, batch_002.json: {len(batch2)} events")
    print(f"Files written under {OUT.resolve()}")


if __name__ == "__main__":
    main()