# thrift-jobs

One folder per reel (job.json, spec.json, item jsons + photos, vo/full.wav, caption.txt).
Pushing a job.json renders it on GitHub Actions (workflow: Render thrift reel) and publishes release thrift-<folder>.
Footage is referenced by Google Drive links in job.json, never committed here.
