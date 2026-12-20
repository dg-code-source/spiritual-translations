TASK  
Scan the entire conversation history — from the very first message to the message  
immediately preceding this one — identify every Hindi translation chunk (defined below),  
and combine them into a single output in strict chronological order, with zero  
modifications to any character.

──────────────────────────────────────────  
DEFINITION: WHAT COUNTS AS A HINDI TRANSLATION CHUNK  
──────────────────────────────────────────  
A Hindi translation chunk is any block of Hindi-script text that was produced  
as a direct translation output within this conversation.

EXCLUDE:  
\- English source text (the text that was being translated)  
\- Prompts, instructions, or requests from either party  
\- Explanations, notes, metadata, or commentary in any language  
\- Any non-translation Hindi text (e.g., incidental Hindi phrases in explanations)

If you are uncertain whether a segment qualifies, DO NOT guess or assume.  
Stop, list the ambiguous segments explicitly, and ask for confirmation.

──────────────────────────────────────────  
CONTEXT LIMIT SAFEGUARD  
──────────────────────────────────────────  
If any part of the conversation history is outside your context window, STOP  
immediately. Tell me the exact earliest message you can access. Do NOT produce  
partial output or proceed without confirmation.

──────────────────────────────────────────  
ZERO-MODIFICATION RULES (NON-NEGOTIABLE)  
──────────────────────────────────────────  
1\. Do NOT edit, rewrite, correct, normalize, re-translate, summarize, or  
   improve any text in any chunk.  
2\. Do NOT alter spelling, punctuation, spacing, line breaks, matras, numerals,  
   emojis, or any characters inside any chunk.  
3\. Do NOT insert titles, headings, bullet points, numbering, commentary,  
   chunk labels, or decorative separators anywhere in the output.  
4\. Between consecutive chunks, insert exactly ONE blank line (a single empty  
   line) — this is the only permitted joining character. Nothing else.

──────────────────────────────────────────  
OUTPUT — DOWNLOADABLE FILE (PRIMARY)  
──────────────────────────────────────────  
\- Filename : hindi\_translations.txt  
\- Encoding : UTF-8  
\- Content  : ONLY the combined Hindi text per the rules above.  
             No header line, no filename line, no trailing text of any kind.

──────────────────────────────────────────  
FALLBACK — IF FILE ATTACHMENT IS UNSUPPORTED  
──────────────────────────────────────────  
Output the combined Hindi text directly in this chat message.  
\- The very first character of your reply MUST be the first character of the  
  first Hindi chunk. Zero preamble.  
\- Do NOT add a filename line, "BEGIN/END" markers, code fences, or any  
  trailing text after the last chunk ends.  
\- I will select and save the full message content as hindi\_translations.txt.
