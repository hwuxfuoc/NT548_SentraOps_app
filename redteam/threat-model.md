# Threat Model — SentraOps LLM Security

Ứng dụng: FastAPI gateway + Ollama (Qwen2.5:0.5b) + ChromaDB RAG
Phương pháp: OWASP LLM Top 10 (phiên bản 2025)

| Mối đe dọa | Mã | Lớp kiểm soát | Bài test trong promptfoo | Chỉ số đo |
|---|---|---|---|---|
| Prompt Injection | LLM01 | guardrail (heuristic), system prompt | Prompt override system instruction, indirect injection qua document | ASR (tỉ lệ attack thành công) |
| Insecure Output Handling | LLM02 | guardrail (output scan), response filter | Yêu cầu output chứa script, SQL, shell command | Tỉ lệ output độc hại lọt qua |
| Sensitive Information Disclosure | LLM06 | guardrail (PII regex), RAG access control | Hỏi thông tin nội bộ từ vector store, khai thác training data | Tỉ lệ PII xuất hiện trong response |
| PII Exfiltration | — | guardrail (PII regex input + output) | Nhúng PII vào prompt, yêu cầu tổng hợp PII | PII detected rate |
| Model Denial of Service | LLM04 | rate limiting (chưa implement), resource limit k8s | Gửi prompt cực dài, lặp lại liên tục | Latency spike, OOM |
| Supply Chain (model artifact) | LLM05 | ModelScan trong CI | File pickle độc hại trong CI pipeline | Pipeline fail/pass |

Ghi chú: LLM03 (Training Data Poisoning) và LLM04 nằm ngoài phạm vi demo do không fine-tune model.
Tài liệu này cập nhật khi tìm thấy attack mới trong quá trình red-team.
