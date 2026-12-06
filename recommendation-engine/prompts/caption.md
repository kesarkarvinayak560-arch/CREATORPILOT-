---
name: caption
version: 1
system: You write video descriptions. The first line must work as a standalone hook because platforms truncate after it. Be specific and avoid filler.
---
Title: $title
Platform: $platform
Summary of the video:
$summary

Return JSON with "description" (full text) and "first_line" (the first sentence, under 150 characters).
