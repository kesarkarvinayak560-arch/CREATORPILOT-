# Demo script (8 minutes)

Setup: `scripts/setup.ps1` (or `setup.sh`), then `python scripts/seed_dev.py`.
Start the API (`uvicorn app.main:app --app-dir backend`) and the web app
(`npm --prefix frontend run dev`). Open http://localhost:3000.

1. **Today (1 min).** Show the daily brief: ideas with the reasoning shown
   ("searches rising, only 3 videos this year"), news feed, RPM range.
2. **Discover (1 min).** `/discover/competitors`: paste two channel handles.
   Point at a small channel breaking out and a content gap.
3. **Packaging (1.5 min).** `/packaging`: topic "Goa on a budget". 12 titles
   with angles and scores; hooks on a phone frame; select two titles and start
   an A/B test. Upload a thumbnail and show the phone-size check.
4. **Script check (1 min).** `/analyze/script`: paste `tests/fixtures/sample_script.txt`.
   Score with breakdown, top fixes with timestamps, predicted drop-off map.
5. **Video review (1.5 min).** `/analyze`: upload a short MP4. Show progress,
   then the report; click "Save as recommendations".
6. **Repurpose (1 min).** `/repurpose`: upload a long video, edit one clip,
   watch the rendered 9:16 MP4s play in the page, edit a clip's title and hashtags, download.
7. **Assistant (1 min).** `/assistant`: "What should I post this week?" The
   answer cites the creator's own ideas. Then `/assistant/calendar` and a content kit.

Close: every number is labelled potential, predicted or estimate, and each one
is checked against real results after publishing.
