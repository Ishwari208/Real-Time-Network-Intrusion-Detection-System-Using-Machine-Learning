# Network Intrusion Detection System (ML-powered)

Real-time network packet capture → feature extraction → RandomForest ML detection → live dashboard.

## Architecture

```
attack_simulator.py  ──►  pipeline.py  ──►  alerts.log
                               │
                    ┌──────────┼──────────────┐
               capture/    features/      detection/
           packet_capture  feature_extractor  predictor
                               │
                        monitor/traffic_monitor
                               │
                         alerts/alert_manager
                               │
                          api/server.py  ──►  frontend/dashboard.html
```

## How to run (3 terminals)

### Terminal 1 — IDS pipeline (needs root for raw packet sniff)
```bash
sudo python3 pipeline.py
```

### Terminal 2 — API server
```bash
uvicorn api.server:app --host 0.0.0.0 --port 8000
```

### Terminal 3 — Attack simulator (needs root for raw SYN packets)
```bash
sudo python3 attack_simulator.py
```

### Browser — Open dashboard
```
frontend/dashboard.html  (open directly in browser)
```

## Why the model detects attacks

The RandomForest was trained on **KDD Cup 99** network data.  
Features are one-hot encoded:

| Column prefix | Meaning | Examples |
|---|---|---|
| `1_*` | protocol_type | `1_tcp`, `1_udp`, `1_icmp` |
| `2_*` | service | `2_http`, `2_private`, `2_ftp` |
| `3_*` | flag | `3_SF` (normal), `3_S0` (SYN flood), `3_REJ` |
| `0`,`4`–`40` | numeric stats | duration, src_bytes, count, serror_rate… |

**Neptune/SYN-flood** signature: `tcp` + `private` + `S0` flag + high `count` + `serror_rate=1.0`

## Key bug fixes applied

1. `features/feature_extractor.py` — Rewrote to produce a proper one-hot encoded `DataFrame` matching the model's 122 training features (old code sent 7 numbers padded with zeros — always predicted "normal").
2. `detection/predictor.py` — Now accepts a `DataFrame` instead of a raw list (avoids silent feature-name mismatch).
3. `monitor/traffic_monitor.py` — Now tracks per-IP rolling stats (`serror_rate`, `count`, `syn_count`) that feed into features.
4. `pipeline.py` — Passes `ip_stats` and TCP flag info to extractor; simplified flow.
5. `attack_simulator.py` — Sends raw SYN packets via scapy instead of full TCP connects.
6. `alerts/alert_manager.py` — Removed broken Windows `msg *` popup; added in-memory buffer for fast API reads.
7. `api/server.py` — Uses in-memory stats instead of re-reading log file every poll.
8. `frontend/dashboard.html` — Added attack rate card, "attacks only" filter, fixed IP regex, smoother chart.
