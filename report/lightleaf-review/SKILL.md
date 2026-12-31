---
name: lightleaf-review
description: Use for reviewable Markdown or LaTeX in a Lightleaf project, or when Angelo requests the same markup on an explicitly named destination such as Overleaf. Preserve human text, respond to ANG comments in place, write for review, and synchronise with the live editor.
---

# Writing with Lightleaf review markup

Portable copy of Angelo's supplied workflow, adapted for this handoff. Use an installed `lightleaf-review` skill if present. Follow the user's latest destination instruction. For this report Angelo explicitly chose **Overleaf** with Lightleaf markup. An Overleaf build displays the macros through `sec/aimarkup.sty`. The Lightleaf editor supplies its own accept and reject controls.

## Read and plan

1. Identify the authorised project by its Git URL, never by remote name alone. An ordinary Lightleaf URL ends in `/git/<32 hex digits>`. Publish only to that Lightleaf project unless the user specifically names a different destination. Keep credentials out of messages, logs, documents and exported files.
2. Fetch the live tip. Read the entire live manuscript and the relevant inputs before deciding where to edit. Respect the author's outline, existing related work, sources, comments and concurrent edits. Never add a parallel essay above their text.
3. For each paragraph decide what it claims and how it advances the argument. Keep plans in a local `planning-notes.md` excluded via `.git/info/exclude`. If the user asks for a plan, show it and any agent briefs and wait for approval. Agree on a new section's core argument before drafting unless the user asks for a draft directly. In the latter case open with a short `\AInote` giving the thesis and claims.
4. Write for the authors to accept or rewrite. Put every proposed paragraph in its own `\AIadd`. A clean rendering is a preview and does not constitute acceptance.

## Mark a logical change at a time

| Mark | Meaning when accepted |
| --- | --- |
| `\AIadd[tag]{new text}` | Keep the words. Rejection drops them. |
| `\AIdel[tag]{old text}` | Remove the words. Rejection keeps them. |
| `\AIdelmoved[tag]{destination}{old block}` | Remove the block at its former place. Propose it at the destination with `\AIadd`. |
| `\AInote[tag]{comment for the author}` | Resolve to remove the note. |
| `\ANG[tag]{author comment}` | Leave exactly as written. Only the author resolves it. |

Replace human prose with `\AIdel[t]{old}\AIadd[t]{new}`. Group related changes with short tags. Never silently rewrite the author's words. Preserve every `\ANG` exactly, including its placement. Answer each request alongside it with an edit or a note. Split deletions around a comment as in `\AIdel[t]{first }\ANG{...}\AIdel[t]{ last}\AIadd[t]{new}`. Report the comments addressed and any decisions still open.

Balance braces, including TeX groups, and close each tag with `]`. Escaped `\{` and `\}` do not count as delimiters. Use a single backslash before a mark. A doubled one disables it. In Markdown keep heading markers at the start of the line, as in `## \AIadd[t]{Title}`. Code spans do not protect markup. Markdown recognises four AI macros, allows nested marks up to depth 16, leaves `%` literal and shows author comments only in the editor. In LaTeX, `%` starts a comment. Keep floats outside the macros, group a table as one reviewable tabular, and never run a struck deletion across paragraphs, headings or lists. Use `\section{\AIadd[t]{Title}}` for a heading. Add a one-line markup key to a new document when absent.

## Write the argument

Open with a concrete event, decision or number. Explain why it matters before giving the abstraction. Keep a paragraph only if its claim fits in a sentence. Prefer short familiar terms and enough connective prose for the argument to flow. Avoid announcements, literature inventories and detail without a claim. Use sources as evidence. The style reference is *On the Threats and Prospects of Agent Swarms*.

Cite only material actually read. Prefer accepted or published work and work from known labs or investigators. Ask before adding a very recent unpublished preprint. State publication status when recommending a reference. Retrieve BibTeX, reuse the existing key from `~/Desktop/old_obsidian/zotero.bib` if available, otherwise follow the author's Better BibTeX key pattern such as `ostromGoverningCommonsEvolution1990`. Flag inaccessible records with a `%` comment. Never invent references. In a paper use its existing LaTeX citations and bibliography. In a Distill Markdown post use `<d-cite key="a,b"></d-cite>` and the `.bib` named in front matter. Do not publish to the Obsidian vault or invoke its conversion tool with `--write` without a separate request.

## Deliver against the live tip

Use a repeatable, targeted edit script in a scratch directory. Assert each old anchor occurs once. Use a clean worktree based on the freshly fetched publishing branch to protect uncommitted changes and unpublished commits. If using the original checkout, safeguard local edits and restore them after the push. Never overwrite the live file with an older draft.

Fetch, confirm the base, apply the targeted edits, inspect the diff and validate both previews. Commit one logical change with an explanatory body and the session-provided co-author trailer if one is provided. Push only the reviewed change to the authorised branch. If the editor has moved, fetch again, read the new content and reapply the changes to the new tip. Revisit missing anchors by hand. Never force a push. Confirm the remote branch and commit with another fetch, `git log` and `git ls-remote`. Report the manuscript path and commit. Keep notes, evidence files, credentials and build products out of the editor project unless separately requested.
