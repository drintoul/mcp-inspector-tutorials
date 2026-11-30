# Lesson 04 — Prompts

**Goal:** list prompts, fill in arguments, and preview the rendered messages.

Prompts are reusable message templates a server offers to clients. A prompt
function returns one or more *messages* (user/assistant turns) — the client
slots them into a conversation.

## The prompts (defined in `mcp_template/prompts/lessons.py`)

| Prompt               | What it demos                          |
| -------------------- | -------------------------------------- |
| `greeting`           | Returns a plain string → one message   |
| `summarize_document` | A string + an argument with a default  |
| `code_review`        | Two arguments                          |
| `brainstorm`         | A multi-message conversation           |

## Steps

1. Open the **Prompts** tab — that's a `prompts/list` request.
2. Click **`greeting`**, fill in `name`, hit **Get Prompt**. The response
   shows a `messages` array — one user message. A plain `str` return becomes
   a single user message automatically.
3. **`summarize_document`**: leave `focus` empty (it defaults to
   `"key points"`) — the Inspector still sends a `prompts/get` with your
   arguments; the server applies the default.
4. **`code_review`**: paste a few lines of code and pick a `language`.
5. **`brainstorm`**: get it and look at the *rendered conversation* —
   `UserMessage`/`AssistantMessage` objects from the code become alternating
   turns. This is how servers hand clients a scripted multi-turn dialog.

## What to notice

- Prompt arguments are always strings on the wire — there's no typed schema
  like tools have.
- The Inspector only *previews* messages; a real client (Claude, an IDE)
  would insert them into the chat.
- `prompts/get` appears in the Protocol view with your arguments.

## Try it

- Call `summarize_document` with the text of `docs://welcome.md` (read it in
  the Resources tab first — lesson 05).

→ Continue to `tutorial://05-resources`
