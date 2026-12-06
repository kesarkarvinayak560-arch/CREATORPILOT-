"use client";

import { useState } from "react";
import { ErrorState } from "@/components/states";
import { Card, PageHeader, buttonClass } from "@/components/ui";
import { AnalysisProgress } from "@/features/analyze/components/AnalysisProgress";
import { CaptionEditor } from "../components/CaptionEditor";
import { ClipCandidates } from "../components/ClipCandidates";
import { ClipTimeline } from "../components/ClipTimeline";
import { ExportPanel } from "../components/ExportPanel";
import { useRepurpose } from "../hooks/useRepurpose";

/** Upload one long video; the job picks the best moments and renders them as playable 9:16 MP4s. */
export function RepurposePage() {
  const { job, project, updateClip, error } = useRepurpose();
  const [selected, setSelected] = useState([]);
  const [editing, setEditing] = useState(null);
  const jobId = project?.job_id ?? job.result?.id;
  const clips = project?.clips ?? job.result?.clips ?? [];

  function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const file = form.get("file");
    if (!(file instanceof File) || !file.size) return;
    setSelected([]);
    setEditing(null);
    job.run(form);
  }

  const toggle = (id) => setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));
  const editingClip = clips.find((c) => c.id === editing);
  const running = job.result && (job.result.status === "queued" || job.result.status === "processing");

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Repurpose" subtitle="One long video in, playable Shorts and Reels out. Watch every clip before it goes live." />
      <Card>
        <form onSubmit={submit} className="flex flex-wrap items-end gap-3">
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Long video
            <input name="file" type="file" accept="video/*" required className="rounded-xl border border-line bg-surface p-3" />
          </label>
          <button disabled={job.starting || running} className={buttonClass("primary", "lg")}>
            {job.starting ? "Uploading..." : "Make clips"}
          </button>
        </form>
      </Card>
      {(job.error || error) && <ErrorState message={job.error || error} />}
      {running && <AnalysisProgress status={job.result.status} progress={job.result.progress} />}
      {running && <p className="text-sm text-muted">Finding moments and rendering MP4 clips. Long videos take a few minutes.</p>}
      {clips.length > 0 && (
        <>
          <ClipTimeline clips={clips} activeId={editing} onSelect={setEditing} />
          <div className="grid gap-5 xl:grid-cols-[3fr_2fr]">
            <ClipCandidates
              jobId={job.result?.status === "done" ? jobId : null}
              clips={clips}
              selected={selected}
              onToggle={toggle}
              onEdit={project ? setEditing : undefined}
              activeId={editing}
            />
            <div className="flex flex-col gap-5">
              {project && editingClip && (
                <CaptionEditor
                  key={editingClip.id}
                  clip={editingClip}
                  onSave={(id, changes) => updateClip(id, changes)}
                  onDelete={(id) => {
                    updateClip(id, { deleted: true });
                    setSelected((s) => s.filter((x) => x !== id));
                    setEditing(null);
                  }}
                />
              )}
              {project && jobId && <ExportPanel project={project} jobId={jobId} selected={selected} />}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
