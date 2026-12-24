# Operational Efficiency & Analytics Dashboard
IT support ticket operations. **All data is synthetic**, and a Database-team queue delay is deliberately planted for the analysis to find.

This project analyses IT support ticket operations to show where time is lost and service targets are missed.

A Python pipeline generates ticket data, removes duplicate and invalid records, and validates timestamps.
PostgreSQL views calculate triage, queue, work and resolution times, plus SLA breaches.
DAX measures and a build guide support a Power BI report covering SLA compliance, bottlenecks and ticket-level detail.

## Key finding: 
the Database team averages 24.9 queue hours against about 8 for other teams, with a 27.3% SLA breach rate.

Note: all data is synthetic, and the Database team delay was deliberately built in to demonstrate the analysis.

## Tools: 
Python, pandas, PostgreSQL, SQL, Power BI, DAX

## Run
    pip install pandas numpy
    python pipeline.py
    createdb opsdb
    psql -d opsdb -f sql/schema_and_views.sql

## Build the report in Power BI Desktop
1. Get data > PostgreSQL > server `localhost`, database `opsdb` > select `v_tickets` (Import).
2. Add each line of `powerbi/measures.dax` as a new measure. Format the % measures as percentage.
3. Page 1, Overview: cards for Tickets, SLA Compliance %, Avg Resolution Hrs, Reopen Rate %; line chart of SLA Compliance % by created_date (month); slicers for team and priority.
4. Page 2, Bottlenecks: stacked bar by team of the averages of triage_hrs, queue_hrs, work_hrs; matrix of team x priority with SLA Compliance %, font colour set by field value `SLA Flag`.
5. Page 3, Ticket detail: table of ticket_id, team, priority, resolution_hrs, sla_breached. Set it as a drill-through page on `team`.
6. Save as `ops_dashboard.pbix` and add page screenshots to this README.

The 90% SLA threshold is an assumption; change it in `SLA Flag`.
