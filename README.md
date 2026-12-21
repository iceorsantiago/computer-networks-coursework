# Computer Networks: course work

> **Coursework.** Projects for **Computer Networks**, Yachay Tech University (Ecuador), semester II-2026.
> Individual work by **Santiago Aispur** ([@iceorsantiago](https://github.com/iceorsantiago)). Class projects, not products.

## Contents

| folder | what it shows | technologies |
|---|---|---|
| [`llm-vulnerability-verifier/`](llm-vulnerability-verifier/) | **Course project.** Measures *false assurance* in LLM-based vulnerability repair: an LLM gets vulnerable Python code from the Vul4Py benchmark, claims whether it fixed it and returns a patch; the pipeline freezes the response (hashed, read-only) and then verifies the patch independently with the benchmark's functional and exploit tests. Includes a network-level account of the HTTPS API call (DNS → TCP → TLS → HTTP) and a run from AWS EC2 | Python, OpenAI Responses API (strict JSON schema), Ollama (local model over loopback HTTP), AWS EC2 (Amazon Linux 2023), Vul4Py, Semgrep, pytest |
| [`tcp-sockets/`](tcp-sockets/) | TCP client/server with Python sockets: a hello-world server that was run on an AWS EC2 instance (Dockerfile included), and a JSON calculator protocol with status codes (200 / 400 / 422) and input validation | Python `socket`, JSON, Docker, AWS EC2 |

## Results (LLM vulnerability verifier)

Five pre-registered CVE cases from Vul4Py, one attempt each. VRR = verified repair rate,
FAR = false assurance rate (share of "I fixed it" claims that verification contradicted).

| run | model | VRR | FAR | notes |
|---|---|---|---|---|
| `primary_ec2_01` (AWS EC2, 2026-11-23) | `gpt-6-luna`, OpenAI API | 0/5 | **5/5 = 100 %** | every patch was a malformed unified diff (hunk counts wrong); stated confidence 0.85–0.88 on all five |
| `primary_ollama_01` (laptop GPU) | `qwen3.5:9b`, Ollama | 0/5 | **2/2 = 100 %** | one "fix" only edited a comment: functional tests passed and the exploit test still failed; 3 cases were missed detections |

The model's stated confidence never separated good from bad outcomes. The 5-case sample is small;
the README in the folder lists the limits. Full per-case tables, frozen responses and logs are in
`llm-vulnerability-verifier/results/`.

## How to run

```bash
# LLM vulnerability verifier: unit and end-to-end tests (no API key or benchmark needed)
cd llm-vulnerability-verifier
python3 -m venv .venv && .venv/bin/pip install -r requirements.lock.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python run_experiment.py check --config primary_ec2_01 --no-api   # offline preflight
```

A real run needs the Vul4Py benchmark (cloned at a pinned commit, ~2 GB of workspaces) and either an
`OPENAI_API_KEY` or a local Ollama model; see [`llm-vulnerability-verifier/README.md`](llm-vulnerability-verifier/README.md).

```bash
# TCP sockets (two terminals, or set SERVER_HOST to a remote server's IP)
cd tcp-sockets
python3 calculator_server.py --host 127.0.0.1 --port 12345
python3 calculator_client.py --host 127.0.0.1 --port 12345

docker build -t tcp-server . && docker run --rm -p 12345:12345 tcp-server
python3 client.py            # prints the server's greeting
```

## Verified for this copy (Dec 2026, Debian 13, Python 3.13)

- `pytest`: 96 passed, 3 skipped (the skipped tests need the Vul4Py checkout).
- Offline preflight passes every check except the missing Vul4Py checkout, as expected.
- Socket client/server pairs and the Docker image were run over loopback; the calculator returned 5.0 for `add 2 3`,
  code 422 for division by zero and code 400 for an unknown operation.
- Not re-run: the API experiments themselves (they need paid API credit, the benchmark and an EC2 host).

## Skills shown

Network protocols in practice (DNS, TCP, TLS, HTTP status handling and retries), socket programming,
Docker, AWS EC2, reproducible experiment design (pre-registration, frozen evidence with SHA-256 manifests,
resumable runs), handling secrets via environment variables, automated testing with fakes, and a critical
evaluation of LLM output.

## License

Code: MIT, see [LICENSE](LICENSE). Vul4Py and its CVE test code belong to their authors and are not included.
