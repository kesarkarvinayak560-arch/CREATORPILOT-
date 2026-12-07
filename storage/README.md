# Local object storage

Development stand-in for the S3 buckets (`data-platform/object_storage`).
The API writes under `DATA_DIR/storage/<bucket>/<user_id>/...`; this folder
documents the bucket layout and can be mounted as that root in Docker.

| Bucket | Contents |
|---|---|
| `uploads/` | Source videos and thumbnails as uploaded |
| `processed/` | Extracted audio, sampled frames, transcripts |
| `clips/` | Rendered 9:16 clips (`DATA_DIR/clips/<job_id>/<clip_id>.mp4`, written by `clip_renderer`) |
| `thumbnails/` | Thumbnail variants |

Everything except the `.gitkeep` files is git-ignored.
