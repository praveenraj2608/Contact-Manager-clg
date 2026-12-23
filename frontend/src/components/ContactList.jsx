import React from "react";
import ContactCard from "./ContactCard.jsx";

export default function ContactList({
  contacts,
  loading,
  query,
  editingId,
  deletingId,
  onEdit,
  onDelete,
}) {
  if (loading) {
    return (
      <div className="state-box" role="status">
        Loading contacts...
      </div>
    );
  }

  if (contacts.length === 0) {
    return (
      <div className="state-box">
        {query.trim() ? (
          <>
            <h3>No matches found</h3>
            <p>No contacts match &ldquo;{query.trim()}&rdquo;.</p>
          </>
        ) : (
          <>
            <h3>No contacts yet</h3>
            <p>Add your first contact using the form.</p>
          </>
        )}
      </div>
    );
  }

  return (
    <div className="contact-list" role="list">
      {contacts.map((contact) => (
        <ContactCard
          key={contact.id}
          contact={contact}
          onEdit={onEdit}
          onDelete={onDelete}
          isEditing={editingId === contact.id}
          isDeleting={deletingId === contact.id}
        />
      ))}
    </div>
  );
}
