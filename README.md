# ElectoralScope

Do tighter races coincide with higher turnout in India's 2024 Lok Sabha election?

Open dashboard.html in a browser. Select Delhi or search for Lucknow. Reset to compare all contested constituencies. The dashboard works offline.

## Run in VS Code

Open the extracted folder. In the integrated PowerShell terminal run the following with Python 3.10 or later. No third-party packages are needed.

    py -3 analysis.py
    py -3 -m unittest
    Start-Process .\dashboard.html

Run node test_dashboard.cjs for optional dashboard logic tests with Node 18+. Edit template.html and rerun the analysis to change the dashboard. The SQLite database contains the seats table. The query in states.sql generates states.csv. For Power BI, import seats.csv and calculate grouped turnout as 100 * SUM(voters) / SUM(electors).

Read REPORT.md for results and limitations. In seats.csv, previous and turnout are percentages for 2019 and 2024. Change and gap are percentage points. Margin is a vote count. Winner and runner are vote totals.

## Election Commission of India sources

The CSV inputs contain selected fields extracted from these tables. The reproducible analysis starts with those local snapshots.

- [2019 turnout annex in the 30 April 2024 press note](https://elections24.eci.gov.in/docs/Gw9Dq3DfAm.pdf) — 543 rows. The serial number is specific to this table.
- [2024 report 13, PC-wise voter turnout](https://www.eci.gov.in/eci-backend/public/all_files/GE-2024-statistical-report/13-PC-Wise-Voters-Turn-Out.pdf) — state, constituency number and name, electors, voters and published turnout.
- [2024 report 4, successful candidates](https://www.eci.gov.in/eci-backend/public/all_files/GE-2024-statistical-report/4-List-Of-Successful-Candidate.pdf) — valid votes, winner votes, runner-up votes and margin. Records were aligned by report serial and constituency number, retaining report 13 names. Surat was uncontested and absent from both tables.

The 2024 reports are for academic and research use. Statutory forms maintained by returning officers are authoritative.
