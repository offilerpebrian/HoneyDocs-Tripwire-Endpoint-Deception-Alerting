# HoneyDocs Tripwire — Endpoint Deception & Alerting

## Ringkas
Menanam dokumen umpan (honeydocs) ber-token unik di folder sensitif. Saat diakses/dimodifikasi, sistem memicu alert via log, Webhook (Slack/Discord), atau Telegram. Tujuan: deteksi awal aktivitas mencurigakan (malware/enumerator/insider).

## Instalasi
```bash
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
