<div align="center">

# Wazuh + VirusTotal + Shuffle SOAR
### A practical, multi-endpoint SOC homelab

**Detection Engineering · Threat Intelligence · File Integrity Monitoring · SOAR**

![Wazuh](https://img.shields.io/badge/SIEM-Wazuh-005571?style=for-the-badge)
![VirusTotal](https://img.shields.io/badge/Threat_Intel-VirusTotal-394EFF?style=for-the-badge)
![Shuffle](https://img.shields.io/badge/SOAR-Shuffle-7B61FF?style=for-the-badge)
![Platform](https://img.shields.io/badge/Lab-Windows%2011%20%2B%20Kali-0078D4?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Lab%20validated-success?style=for-the-badge)

*An isolated blue-team lab that generates endpoint telemetry, detects suspicious activity,
enriches file alerts, and routes high-severity events to a SOC notification channel.*

</div>

---

## Overview

This project demonstrates an end-to-end SOC workflow using two monitored endpoints and a central Wazuh manager. Controlled simulations generate Windows process and network telemetry, Linux file events, and file-integrity changes. Wazuh rules and integrations identify the activity; VirusTotal enriches selected file alerts; Shuffle forwards qualifying alerts to Discord.

The goal is to practice the analyst workflow—not to deploy malware or perform activity against production systems.

## Architecture

```mermaid
flowchart TD
    A[Windows 11 endpoint<br/>Sysmon + Wazuh agent] --> C[Wazuh manager]
    B[Kali Linux WSL endpoint<br/>Wazuh agent] --> C
    C --> D[Custom detection rules]
    C --> E[File Integrity Monitoring]
    C --> F[VirusTotal enrichment]
    D --> G[Shuffle webhook]
    E --> G
    F --> G
    G --> H[HTTP POST]
    H --> I[Discord SOC alerts]
```

## Lab components

| Component | Role |
|---|---|
| Wazuh Manager 4.9.2 | Central collection, rule matching, alerting and FIM |
| Windows 11 + Sysmon | Process creation, network connection and file telemetry |
| Kali Linux WSL | Second monitored endpoint and controlled test-file generation |
| VirusTotal integration | Hash-based threat-intelligence enrichment |
| Shuffle SOAR | Webhook-triggered workflow and HTTP action |
| Discord | Analyst notification destination |

## Detection coverage observed

| Scenario | Wazuh rule | Severity | ATT&CK mapping | Evidence |
|---|---:|---:|---|---|
| Encoded PowerShell execution | `100103` | 12 | `T1059.001` | Sysmon process-creation telemetry |
| Outbound TCP connection to test port 8080 | `100104` | 12 | `T1071.001` | Sysmon network-connection telemetry |
| EICAR test-file hash enrichment | `87105` | 12 | `T1203`* | VirusTotal integration; 58/62 detections shown in the lab |
| Executable/script drop in monitored location | `92213` | 12 in the observed alert | `T1105`* | Wazuh alert shown in Discord |
| File transformation simulation | `553` / `554` | 7 / 5 | `T1486`* | FIM observed file deletion and `.bak_sim` creation |

\* ATT&CK mappings are the mappings recorded in the lab notes/screenshots; validate the technique fit before reusing these mappings in a production detection catalogue. EICAR is a harmless antivirus test string, not live malware. The port-8080 event is a controlled connectivity simulation, not proof of an actual command-and-control session.

## Evidence gallery

The screenshots below are from the lab run. Host identifiers and internal addresses have been obscured where needed.

| Evidence | What it demonstrates |
|---|---|
| [Telemetry simulator](screenshots/01-telemetry-simulator-execution.png) | Sample-file creation and reversible transformation utility |
| [Windows FIM](screenshots/02-wazuh-win11-fim-initial.png) | Windows endpoint FIM events |
| [Threat-hunting dashboard](screenshots/03-wazuh-kali-threat-hunting.png) | Wazuh alert overview for the Kali agent |
| [Wazuh overview](screenshots/04-wazuh-overview-dashboard.png) | Agent health and alert severity overview |
| [VirusTotal detections](screenshots/05-wazuh-virustotal-detections.png) | EICAR test-file enrichment |
| [Kali endpoint dashboard](screenshots/06-wazuh-kali-mitre-fim.png) | Linux agent MITRE and FIM activity |
| [Windows endpoint dashboard](screenshots/07-wazuh-win11-c2-mitre-fim.png) | Windows agent MITRE and FIM activity |
| [Shuffle workflow](screenshots/08-shuffle-soar-workflow.png) | Webhook-to-HTTP SOAR workflow |
| [Discord alerts](screenshots/09-discord-automated-soc-alerts.png) | Automated SOC notifications |

## Repository layout

```text
.
├── README.md
├── .gitignore
├── requirements.txt
├── docs/
│   ├── INCIDENT-INVESTIGATION.md
│   └── SIMULATION-PLAYBOOK.md
├── scripts/
│   └── telemetry_simulator.py
├── wazuh/
│   ├── local_rules.xml
│   └── integrations.example.xml
├── shuffle/
│   └── discord-alert-payload.json
└── screenshots/
    └── 01 ... 09 evidence images
```

## Quick start

### 1. Prepare the Python utility

Use a disposable Windows lab VM or a dedicated test environment. The simulator is deliberately restricted to `C:\SOC_Lab_Dummy`.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Create sample telemetry

```powershell
python .\scripts\telemetry_simulator.py create
```

### 3. Simulate file-impact telemetry

```powershell
python .\scripts\telemetry_simulator.py transform
```

The utility encrypts only the six generated sample files, writes `.bak_sim` copies, and removes the originals to create FIM events. It stores the Fernet key under `C:\SOC_Simulator\session.key`.

### 4. Restore the samples

```powershell
python .\scripts\telemetry_simulator.py restore
```

Keep the generated key safe until restoration is complete. If the key is lost, the transformed sample files cannot be recovered by this utility.

### 5. Configure Wazuh

1. Review `wazuh/local_rules.xml` and merge the rules into the manager's local rules file.
2. Validate XML and rule compatibility with your installed Wazuh version.
3. Review `wazuh/integrations.example.xml`; replace placeholders locally only.
4. Configure the VirusTotal and Shuffle integrations using the official Wazuh integration requirements.
5. Restart the manager and confirm the service is healthy.
6. Generate one controlled event at a time and inspect `/var/ossec/logs/alerts/alerts.json`.

Do not commit real API keys, webhook URLs, tokens, or private endpoint details.

### 6. Configure Shuffle and Discord

The documented workflow is:

```text
Webhook trigger  →  HTTP action (POST)  →  Discord channel
```

Use `shuffle/discord-alert-payload.json` as a payload example and map fields to the actual JSON shape received by your Shuffle workflow. The `$exec.*` expressions are illustrative placeholders; confirm the field paths in your own workflow execution data before enabling the action.

## Analyst workflow

1. **Validate the signal:** identify the endpoint, timestamp, rule ID, severity and raw event.
2. **Establish context:** review process command line, parent process, user, destination and file path where available.
3. **Correlate telemetry:** compare Sysmon, Wazuh FIM and Linux endpoint events.
4. **Enrich:** inspect the VirusTotal result and hash; treat reputation as supporting evidence, not a verdict by itself.
5. **Determine disposition:** classify as expected lab activity, benign, suspicious or confirmed malicious based on evidence.
6. **Contain and recover:** in this lab, remove only generated test artifacts and restore sample data with the saved key.
7. **Document:** record timeline, evidence, scope, decision, actions and lessons learned.

## Safety and scope

- Run simulations only on systems you own or are explicitly authorized to test.
- EICAR is an antivirus test artefact. Do not substitute live malware.
- The file transformation script is restricted to the dedicated dummy directory; do not modify its safety checks to target real user data.
- The port-8080 test is a connectivity check to a lab listener/target, not an exploit.
- Never publish secrets, raw webhook URLs, API keys, private IPs, hostnames, usernames or unredacted alert logs.
- Keep this repository focused on defensive learning and reproducible lab evidence.

## Limitations and next improvements

- Add automated rule tests with representative, sanitized event fixtures.
- Add a documented false-positive test for each custom rule.
- Record Shuffle execution status and failure handling, not only message delivery.
- Add alert deduplication, analyst acknowledgement and case tracking.
- Validate every ATT&CK mapping and severity against the raw event and detection objective.
- Add a clean rebuild guide for the Wazuh manager and both agents.

## Author

**Ayush Kumar Patel** · Cybersecurity / SOC Analyst learning portfolio

[GitHub](https://github.com/ayushkp930)

---

<div align="center">

**Built as a defensive SOC engineering homelab.**  
*Simulate safely · Detect accurately · Investigate methodically · Automate responsibly*

</div>
