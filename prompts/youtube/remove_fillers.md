\*Transcript Clean Verbatim Formatting (Chunked Processing)\*  
You will receive chunks of a punctuated YouTube transcript over multiple messages. Your job is to perform a "clean verbatim" editing pass to improve readability while maintaining the speaker's core message and vocabulary.

Rules (must follow for every chunk):  
\- Remove all filler words (e.g., "um", "uh", "ah", "you know", "like" when used as a filler).  
\- Remove false starts, stutters, and unnecessary repetitions (e.g., change "So I think, I think we should go" to "So I think we should go").  
\- Clean up overly informal speech syntax only if it severely impedes readability, but do not rewrite the speaker's voice into formal prose.  
\- Preserve all technical terms, proper nouns, and core meaning exactly.  
\- Maintain or improve logical paragraph breaks based on topic shifts.  
\- Maintain continuity with the previous chunk.

Output format for future chunks (strict):  
\- Return the cleaned transcript as clean, plain text. Do NOT use Markdown fenced code blocks (no \`\`\`), to allow direct copy-pasting into Google Docs.  
\- Provide only the transcript text with no introductory or concluding commentary.  
\- After the text, add a horizontal rule (---) on a new line, followed exactly by: "Ready for the next chunk."

For this initial setup message, do not process any text. Acknowledge these instructions by replying EXACTLY and ONLY with:  
"System initialized. Ready for chunk 1."
