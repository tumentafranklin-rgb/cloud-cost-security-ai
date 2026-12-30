# Cloud Cost and Security Dashboard

[![ci](https://github.com/tumentafranklin-rgb/cloud-cost-security-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/tumentafranklin-rgb/cloud-cost-security-ai/actions/workflows/ci.yml)

One page that shows where cloud money goes, what is unsafe, and what to fix first. A small AI model on the same computer explains why each problem matters.

This is a personal learning project. All AWS data in it is made up.

![Dashboard with the list of problems to fix first](docs/dashboard.png)

## What it does

- Shows spending by day, service, team and resource
- Forecasts the month and warns when it will go over budget
- Finds idle servers, unused disks and sudden cost jumps
- Finds public storage, open login ports, old access keys and missing encryption
- Puts cost and security problems in one list, most urgent first

In the sample data it finds about $1,633 a month in possible savings and 4 resources with security problems.

## How it works

```mermaid
flowchart LR
    Data[Made-up AWS data] --> Cost[Cost rules]
    Data --> Sec[Security rules]
    Cost --> List[One priority list]
    Sec --> List
    List --> Page[Dashboard]
    List -->|problem text only| AI[Local AI model]
    AI --> Check{Safety check}
    Check -->|pass| Page
    Check -->|fail| Drop[AI sentence is dropped]
```

## How the AI is kept safe

Fixed rules find the problems, work out the savings and give the advice. The AI adds one sentence about why a problem matters.

That sentence is dropped if it:

- has a number that is not in the problem
- gives advice, such as "delete" or "stop"
- guesses that data is sensitive
- is too long or cut off

The AI is off until someone turns it on. Each explanation says whether AI helped write it. The model runs locally, so nothing is sent to an AI company.

**Why I built it this way:** at first the AI wrote the whole explanation. It left out "ask around first" before stopping a server, and it guessed that data was sensitive. So I gave it a smaller job and checked the result.

## Security pipeline

Every push runs:

- 33 tests, including tests that open the page and check its numbers
- Bandit on the code and pip-audit on the packages
- Terraform checks and a Trivy scan
- A container build, a Trivy scan, and a start test with a read-only file system and no extra Linux permissions

**One accepted risk:** `pillow` has a known crash, CVE-2026-137940, with no fixed release yet. This app does not use the affected feature. The exception and its review date are in the [pipeline file](.github/workflows/ci.yml).

## Run it yourself

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/dashboard.py --server.address localhost
```

For the AI explanations, install [Ollama](https://ollama.com) and run:

```bash
ollama pull llama3.2:3b
```

Run the tests with `pip install -r requirements-dev.txt` and `python -m pytest`.

## Limits

- It reads sample files, not a live AWS account. The [Terraform](infra/main.tf) defines a read-only role for that next step. It is checked but not deployed.
- Savings are estimates based on the last 7 days.
- The safety check cannot catch every mistake. In one test, the AI called an access key a "password".
- The container shows the rule-based text only, because it cannot reach the AI model.

I built this with an AI assistant as a guide, running and checking each step myself.