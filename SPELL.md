# Blood Mind — the spell

**Status:** Cast

## Purpose

The spell sends one bounded prompt to one named local model endpoint and returns the reply, bounded again on the way back. The spell is the Communion writing's local-AI first fruit. The model proposes text. This spell only carries it, inside fences it names: a Gate judgement on the endpoint, a hard bound on the prompt, a wire limit on the reply, and the reply returned as data.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds Fs reads of the policy file and the prompt file, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the two files named in its arguments and posts only to the endpoint named in its second argument. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## The local exception

The endpoint is local, and locality is an exception, never an ambience. A policy for this spell must name the endpoint's host and port exactly. The policy must carry `allow_http true` and `allow_private true` in the open. That pair is the explicit, narrow private-address exception the adoption record requires. The Terratran1 policy in this chapter's fixtures names one host (`100.70.136.87`), one port (1234), and nothing else. No policy in this chapter reaches a public address.

## Protocol

Usage: `blood_mind <policy-file> <endpoint-url> <prompt-file>`.

On success, one receipt line, then the reply content verbatim:

```
MIND status=<s> prompt_bytes=<p> reply_bytes=<n> fnv1a64=<d> endpoint=<u>
<content>
```

Exit 0. The digest is FNV-1a 64 over the full reply body. The digest is a checksum. The digest is not a cryptographic hash.

- `DENY rule=<rule> url=<u>` — the Blood Gate verdict, verbatim. Exit 1. No request was built.
- `EXCEEDED limit=<max> len=<n> url=<u>`. Exit 1. The reply passed the limit at the wire, and no content is printed.
- `POST_ERROR url=<u>`. Exit 1. The transport failed.
- `MIND_ERROR error=bad_response endpoint=<u>`. Exit 1. The reply did not decode, or it carried no content.
- `MIND_ERROR prompt_too_large limit=4096 bytes=<n>`. Exit 2. The prompt file passed the bound, and nothing was sent.
- `MIND_ERROR file=<path>`, `MIND_ERROR usage`. Exit 2.
- `POLICY_ERROR line=<n>`, `POLICY_ERROR file=<path>`. Exit 2, exactly as Blood Gate reports it.

## The request

The request is an OpenAI-shaped chat completion: model `local`, temperature 0, one user message holding the prompt. The prompt enters the body as data. The spell JSON-escapes it, and the escaping is what keeps it data. The reply returns as text. The reply is never an instruction to this spell, and this spell obeys no part of it.

## Limits

The prompt file holds at most 4096 bytes. The response limit is 32768 bytes at the wire. The request timeout is 60 seconds, sized for a local model that thinks before it answers. One prompt, one endpoint, one request per run. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Proof tiers

This chapter carries two tiers, and names them apart.

- **Tier (a) — mechanics, proven.** Blood Mock serves a chat-completion fixture on loopback. The full chain runs: the prompt bound, the Gate judgement, the request build, the wire limit, the reply decode, the receipt line. The cross-check agrees on every byte.
- **Tier (b) — the live endpoint, attempted and not reached.** On 2026-12-25 the built spell ran against the Terratran1 policy and the real endpoint at `100.70.136.87:1234`. The run earned `POST_ERROR` in about three milliseconds. The failure sits at the network layer: this VM holds no route to the tailnet address, and every control path (direct dial, the tunnel proxy, the B4t helper) fails the same way. The finding is an environment finding. This chapter attaches no theory to it. When the endpoint answers from this VM, the same command is the whole retest, and its receipt will replace this paragraph.

Mind casts on tier (a). Tier (b) stands recorded as attempted, failed at the network layer, and open.

## Failure modes

- A denied endpoint earns no wire contact.
- An oversized prompt earns no wire contact.
- A reply past the limit earns EXCEEDED and no content. The spell never prints a truncated reply as if it were whole.
- An undecodable reply earns `bad_response`. The spell never invents a completion.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-08 (secret isolation — the spell holds no keys and the prompt is the only payload), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
