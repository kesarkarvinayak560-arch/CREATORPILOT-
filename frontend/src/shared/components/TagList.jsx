/** Small chips for hashtags, interests, keywords. */
export function TagList({ items, empty = "Nothing yet." }) {
  if (!items?.length) return <p className="text-sm text-muted">{empty}</p>;
  return (
    <ul className="flex flex-wrap gap-2">
      {items.map((item) => (
        <li key={item} className="rounded-md bg-chip px-2.5 py-1 text-[13px] font-semibold text-muted">
          {item}
        </li>
      ))}
    </ul>
  );
}
