"use client";

import { useCallback, useEffect, useState } from "react";
import { useJob } from "@/lib/useJob";
import { editClip, getClips, openProject, startClips } from "../services/repurposeApi";

/**
 * Long video -> clip job -> editable project.
 * Once the clip job finishes, a review project is opened so clips can be trimmed and exported.
 */
export function useRepurpose() {
  const job = useJob(startClips, getClips);
  const [project, setProject] = useState(null);
  const [error, setError] = useState(null);
  const jobId = job.result?.id;
  const done = job.result?.status === "done";

  useEffect(() => {
    if (!done || !jobId) return;
    let cancelled = false;
    openProject(jobId)
      .then((p) => !cancelled && setProject(p))
      .catch((err) => !cancelled && setError(err.message));
    return () => {
      cancelled = true;
    };
  }, [done, jobId]);

  const updateClip = useCallback(
    async (clipId, changes) => {
      if (!project) return;
      try {
        setProject(await editClip(project.id, clipId, changes));
      } catch (err) {
        setError(err.message);
      }
    },
    [project],
  );

  return { job, project, updateClip, error };
}
