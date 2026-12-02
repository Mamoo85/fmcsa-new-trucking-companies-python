# New trucking companies from FMCSA, in Python

Get the trucking companies that registered a USDOT number in the last few days, filtered by state, operation type and fleet size, as a CSV. Built on the public FMCSA motor carrier census.

```
$ python new_carriers.py --states TX OK LA --days 7 --interstate --for-hire --max 25
25 new carriers -> new_carriers.csv
By state: TX 15, OK 7, LA 3
Fleet size: 1 truck 18, 2-5 trucks 6, 6+ trucks 1
```

First rows of that CSV (contact columns omitted here):

| legal_name | city | state | power_units | registered | operation | authority |
|---|---|---|---|---|---|---|
| WILLIES TRUCKING LLC | NEW IBERIA | LA | 3 | 2026-12-01 | Interstate | Pending |
| ATLAS FREIGHT SOLUTIONS LLC | HOUSTON | TX | 2 | 2026-12-01 | Interstate | Pending |
| SAEED LINE LLC | METAIRIE | LA | 1 | 2026-11-30 | Interstate | Pending |
| KENNYOHMS LOGISTICS LLC | AUSTIN | TX | 1 | 2026-11-30 | Interstate | Pending |
| WSI VENTURES | NORMAN | OK | 2 | 2026-11-30 | Interstate | Pending |

(Real output from a run on 2 December 2026.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [New Trucking Companies: FMCSA Carrier Leads](https://apify.com/transparent_meteorite/fmcsa-new-carrier-leads?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Who uses new-carrier data

A new motor carrier needs insurance, a factoring company, an ELD, fuel cards, a dispatcher, compliance filings (BOC-3, UCR, IFTA), trucks and trailers, usually in its first weeks. Insurance agents, factoring companies, ELD vendors and compliance services all work from lists of new registrations, and freight brokers use them to find fresh capacity.

## Where the data comes from

FMCSA publishes the motor carrier census on [data.transportation.gov](https://data.transportation.gov/) (Socrata). It holds every registered USDOT number with the filing's address, phone, email, fleet size, driver counts, cargo types and operation type. Operating-authority (MC number) status comes from FMCSA's separate authority history. You can query the census yourself; the actor saves you the date filtering, state and fleet filters, authority join, deduplication across runs, and the cleanup of the raw codes.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/fmcsa-new-trucking-companies-python
cd fmcsa-new-trucking-companies-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python new_carriers.py --states TX --days 7
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `--states` | Two-letter codes, empty for all states | all |
| `--days` | Registered in the last N days | `7` |
| `--max` | Hard cap on carriers returned, and paid for | `100` |
| `--interstate` | Only interstate carriers (cross state lines) | off |
| `--for-hire` | Drop private fleets that only move their own goods (contractors, landscapers) | off |
| `--require-phone` | Only carriers with a phone number on file | off |
| `--any-email` | Include carriers with no email on file (default keeps only those with one) | off |
| `--new-only` | Skip carriers an earlier run already returned (for a daily schedule) | off |
| `--csv` | Output path | `new_carriers.csv` |

## Output columns

`legal_name, dba_name, usdot, mc_number, registered_date_iso, city, state, zip, phone, email, power_units, total_drivers, carrier_operation_label, authority_status, cargo_types, safer_url`

The actor returns about 60 fields, including officers, cargo types, hazmat flag, mailing address, mileage and a simple lead score. Add any of them to `CSV_FIELDS`.

## Cost

$0.0024 per carrier (1,000 carriers = $2.40). `--max` caps each run and `--new-only` means a daily schedule never pays twice for the same USDOT number.

## Use the data responsibly

Most new carriers are one-truck owner-operators, and the contact fields are what they filed with FMCSA. If you call, text or email them, follow the TCPA, CAN-SPAM and your state's rules, honour opt-outs, and do not resell the list as a "verified" database.

## Related

- [New Trucking Companies: FMCSA Carrier Leads on Apify](https://apify.com/transparent_meteorite/fmcsa-new-carrier-leads?fpr=rnmakg)
- [FMCSA Insurance Cancellation Leads](https://apify.com/transparent_meteorite/fmcsa-insurance-cancellation-leads?fpr=rnmakg) and [FMCSA Authority Revocation Alerts](https://apify.com/transparent_meteorite/fmcsa-authority-revocation-alerts?fpr=rnmakg), for carriers whose insurance or authority is changing.

Questions or a filter you need? Open an issue here.
