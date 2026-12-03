# Controlled Simulation Playbook

> Use only in an isolated environment that you own or are authorized to test.
> The commands below are validation actions, not instructions to compromise a system.

## Windows endpoint

### Encoded PowerShell telemetry

The sample below only prints a lab marker. It is intended to generate process-creation telemetry for rule `100103`.

```powershell
powershell.exe -NoProfile -EncodedCommand VwByAGkAdABlAC0ASABvAHMAdAAgACIAUwBPAEMAIABTAE8AQQBSACIA
```

### Port 8080 connectivity event

Replace the placeholder with the private address of your own lab listener/target.

```powershell
Test-NetConnection -ComputerName <LAB_TARGET_IP> -Port 8080
```

This creates a network connection attempt; it does not establish that C2 occurred.

### Basic host context

```powershell
whoami /all
Get-LocalGroupMember -Group "Administrators"
```

## Kali / Linux endpoint

### EICAR test string

EICAR is a harmless antivirus test pattern. Use only if your endpoint protection and lab policy permit it.

```bash
mkdir -p /tmp/soc_malware_test
printf '%s' 'X5O!P%%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!' \
  > /tmp/soc_malware_test/eicar_test.com
```

### Cleanup

```bash
rm -rf -- /tmp/soc_malware_test
```

## Validation checklist

- [ ] Confirm both Wazuh agents are active.
- [ ] Confirm system clocks and timezone are understood.
- [ ] Generate one event at a time.
- [ ] Inspect the raw JSON event before relying on the alert title.
- [ ] Confirm the custom rule ID, level and ATT&CK metadata.
- [ ] Confirm VirusTotal enrichment is associated with the expected test file hash.
- [ ] Confirm Shuffle receives the expected JSON structure.
- [ ] Confirm Discord delivery and record any workflow errors.
- [ ] Remove only the lab artifacts created for this exercise.
- [ ] Record false positives, gaps and next tuning steps.
