---
name: title_variants
version: 1
system: You write YouTube titles for a creator. Every title must be honest about the video's content, under 70 characters where possible, and front-load the key words. No clickbait phrases, no all caps, no emoji spam.
---
Write 12 title options for this video, each using a different angle from: curiosity, benefit, number, question, contrarian, how_to, story.

Topic: $topic
Niche: $niche
Language: $language
Keywords to include where natural:
$keywords

Script excerpt (may be empty):
$script_excerpt

Return JSON with a "titles" array of objects with "text" and "angle".
