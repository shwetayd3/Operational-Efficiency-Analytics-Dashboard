"""Generate synthetic IT support tickets with data faults, then clean and validate."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
N = 5000
SLA = {"P1": 8, "P2": 24, "P3": 72, "P4": 120}   # resolution target, hours

def generate():
    created = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 334*24*60, N), unit="min")
    team = rng.choice(["Network", "Application", "Database", "Infrastructure"], N, p=[.25,.4,.15,.2])
    pri = rng.choice(list(SLA), N, p=[.08,.22,.45,.25])
    triage = rng.gamma(2, 1.0, N)
    wait = rng.gamma(2, 4.0, N) * np.where(team == "Database", 3, 1)  # planted bottleneck
    work = rng.gamma(2, 6.0, N)
    at = lambda h: (created + pd.to_timedelta(h, unit="h")).floor("min")
    df = pd.DataFrame({"ticket_id": [f"T{i:05d}" for i in range(N)], "team": team, "priority": pri,
        "created_at": created, "assigned_at": at(triage), "started_at": at(triage+wait),
        "resolved_at": at(triage+wait+work), "reopened": (rng.random(N) < .07).astype(int)})
    # inject faults
    df.loc[rng.choice(N, 150, False), "team"] = df.team.str.lower() + " "
    df.loc[rng.choice(N, 60, False), "priority"] = None
    bad = rng.choice(N, 40, False)
    df.loc[bad, "resolved_at"] = df.loc[bad, "created_at"] - pd.Timedelta(hours=1)
    return pd.concat([df, df.sample(100, random_state=1)], ignore_index=True)

def clean(df):
    log = {"raw_rows": len(df)}
    df = df.drop_duplicates("ticket_id"); log["duplicates_removed"] = log["raw_rows"] - len(df)
    df = df.assign(team=df.team.str.strip().str.title())
    log["missing_priority_removed"] = int(df.priority.isna().sum()); df = df.dropna(subset=["priority"])
    ok = (df.created_at <= df.assigned_at) & (df.assigned_at <= df.started_at) & (df.started_at <= df.resolved_at)
    log["bad_timestamps_removed"] = int((~ok).sum()); df = df[ok]
    log["clean_rows"] = len(df)
    return df, log

if __name__ == "__main__":
    raw = generate(); raw.to_csv("data/tickets_raw.csv", index=False)
    df, log = clean(raw); df.to_csv("data/tickets_clean.csv", index=False)
    print(log)
    hrs = lambda a, b: (df[b]-df[a]).dt.total_seconds()/3600
    df = df.assign(queue=hrs("assigned_at","started_at"), res=hrs("created_at","resolved_at"))
    df["met"] = df.res <= df.priority.map(SLA)
    print(df.groupby("team")[["queue","res","met"]].mean().round(2))
    print("overall SLA", round(df.met.mean(),3), "reopen", round(df.reopened.mean(),3))
    
