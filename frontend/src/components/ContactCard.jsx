import React, { useState } from "react";

function getInitials(name) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || "")
    .join("");
}

export default function ContactCard({
  contact,
  onEdit,
  onDelete,
  isEditing,
  isDeleting,
}) {
  const [confirming, setConfirming] = useState(false);

  function handleDeleteClick() {
    if (!confirming) {
      setConfirming(true);
      return;
    }
    onDelete(contact.id);
    setConfirming(false);
  }

  return (
    <article className={`contact-card ${isEditing ? "contact-card-editing" : ""}`}>
      <div className="contact-main">
        <div className="avatar" aria-hidden="true">
          {getInitials(contact.name)}
        </div>
        <div className="contact-info">
          <h3 className="contact-name">{contact.name}</h3>
          <a className="contact-phone" href={`tel:${contact.phone}`}>
            {contact.phone}
          </a>
          {contact.email && (
            <a className="contact-email" href={`mailto:${contact.email}`}>
              {contact.email}
            </a>
          )}
          {contact.notes && <p className="contact-notes">{contact.notes}</p>}
        </div>
      </div>

      <div className="contact-actions">
        {!confirming ? (
          <>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => onEdit(contact)}
              disabled={isDeleting}
            >
              Edit
            </button>
            <button
              type="button"
              className="btn btn-danger-outline"
              onClick={handleDeleteClick}
              disabled={isDeleting}
            >
              Delete
            </button>
          </>
        ) : (
          <>
            <button
              type="button"
              className="btn btn-danger"
              onClick={handleDeleteClick}
              disabled={isDeleting}
            >
              {isDeleting ? "Deleting..." : "Confirm"}
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => setConfirming(false)}
              disabled={isDeleting}
            >
              Cancel
            </button>
          </>
        )}
      </div>
    </article>
  );
}
