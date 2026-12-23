import React from "react";

export default function SearchBar({
  query,
  onQueryChange,
  sort,
  onSortChange,
  total,
}) {
  return (
    <div className="search-bar">
      <div className="search-input-wrap">
        <span className="search-icon" aria-hidden="true">
          &#128269;
        </span>
        <input
          type="search"
          className="search-input"
          placeholder="Search by name, phone, email, or notes..."
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          aria-label="Search contacts"
        />
        {query && (
          <button
            type="button"
            className="btn-clear"
            onClick={() => onQueryChange("")}
            aria-label="Clear search"
          >
            &times;
          </button>
        )}
      </div>

      <div className="search-controls">
        <select
          className="sort-select"
          value={sort}
          onChange={(e) => onSortChange(e.target.value)}
          aria-label="Sort contacts"
        >
          <option value="name">Sort: Name (A–Z)</option>
          <option value="newest">Sort: Newest</option>
          <option value="oldest">Sort: Oldest</option>
        </select>
        <span className="count-badge">
          {total} {total === 1 ? "contact" : "contacts"}
        </span>
      </div>
    </div>
  );
}
