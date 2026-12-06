import { ErrorState, Skeleton } from "@/components/states";
import { errorMessage } from "@/shared/utils/format";

/** Loading skeleton, error message, or the children once data is there. */
export function AsyncContent({ loading, error, onRetry, children, lines = 3 }) {
  if (error) return <ErrorState message={errorMessage(error)} onRetry={onRetry} />;
  if (loading) {
    return (
      <div className="flex flex-col gap-3" aria-busy="true">
        {Array.from({ length: lines }, (_, i) => (
          <Skeleton key={i} className="h-16" />
        ))}
      </div>
    );
  }
  return children;
}
