<p align="center"><img src="assets/logo.png" alt="Blood Mind" width="280"></p>

# Blood Mind

**Status:** ✅ CAST — built and verified 2026-12-25 (tier (a) mechanics; tier (b) live endpoint attempted and not reached — see Proof tiers)
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` reads of the policy and prompt files and `Stdio`.
**Writing:** Communion (second batch). Mind speaks to COM-03, COM-06, COM-08, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

A bounded local inference caller — the Communion writing's local-AI first fruit. The spell sends one bounded prompt to one named local model endpoint and returns the reply, bounded again on the way back. The model proposes text. This spell only carries it: a Gate judgement on the endpoint, a 4096-byte fence on the prompt, a wire limit on the reply, and the reply returned as data.

## The local exception

Locality is an exception, never an ambience. The Terratran1 policy in `fixtures/` names one host (`100.70.136.87`), one port (1234), and carries `allow_http true` and `allow_private true` in the open — the explicit, narrow private-address exception the adoption record requires. No policy in this chapter reaches a public address.

## Protocol

```
$ blood_mind fixtures/policy-lab.txt http://127.0.0.1:8797/v1/chat/completions fixtures/prompt.txt
MIND status=200 prompt_bytes=55 reply_bytes=277 fnv1a64=1312021601929285201 endpoint=http://127.0.0.1:8797/v1/chat/completions
The court keeps its receipts.

$ blood_mind fixtures/policy-lab.txt http://127.0.0.1:8797/v1/chat/completions /tmp/bigprompt.txt
MIND_ERROR prompt_too_large limit=4096 bytes=5000
```

The request is an OpenAI-shaped chat completion (model `local`, temperature 0, one user message). The prompt is JSON-escaped into the body as data. The reply returns as text and is never an instruction to this spell. The full verdict set stands in [SPELL.md](SPELL.md).

## Proof tiers

- **Tier (a) — mechanics, proven.** Blood Mock serves a chat-completion fixture on loopback, and the full chain runs against it. The cross-check agrees on every byte.
- **Tier (b) — the live endpoint, attempted and not reached.** On 2026-12-25 the built spell ran against the real LM Studio endpoint on Terratran1 (`100.70.136.87:1234`) and earned `POST_ERROR` in about three milliseconds. The failure sits at the network layer: this VM holds no route to the tailnet address, and the control paths (direct dial, the tunnel proxy, the B4t helper) fail the same way. An environment finding, recorded as found, with no theory attached. The retest is the same command when the endpoint answers.

## Caller

`mind.py` is the independent cross-check for tier (a). It ports the request builder and the digest to Python and runs the Blood binary against the Mock fixture and the two fences.

- `python3 mind.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **5/5** (request building with JSON escaping, reply decoding, the prompt bound, the Gate chain's endpoint verdicts, FNV-1a 64 vectors)
- Binary: `blood_mind`, 1,826,560 bytes, native ELF
- Tier (a) live run: Mock completion returned with the exact receipt line and content; the denying policy earned `DENY rule=cleartext_http`; a 5000-byte prompt earned `MIND_ERROR prompt_too_large`, both with no wire contact
- Tier (b) live attempt: `POST_ERROR` against `100.70.136.87:1234` in about 3 ms — network layer, as the controls predicted
- Cross-check: `mind.py check` — **AGREE** on all four cases

## The law

Blood is early pre-alpha: no backward compatibility before 1.0, an ownership checker with known gaps, unaudited cryptography/TLS. Everything in this org is **laboratory work** — no keys, no payments, no production. Mind holds no keys, carries one bounded prompt to one named local endpoint, and treats everything the model says as data. Claims are only what the receipts show.
