import React, { useCallback, useEffect, useState } from "react";
import ContactForm from "./components/ContactForm.jsx";
import ContactList from "./components/ContactList.jsx";
import SearchBar from "./components/SearchBar.jsx";
import {
  createContact,
  deleteContact,
  listContacts,
  updateContact,
} from "./services/contactService.js";

export default function App() {
  const [contacts, setContacts] = useState([]);
  const [total, setTotal] = useState(0);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState("name");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editingContact, setEditingContact] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState(null);

  const loadContacts = useCallback(async (searchQuery, sortOrder) => {
    try {
      setLoading(true);
      setError("");
      const data = await listContacts({ query: searchQuery, sort: sortOrder });
      setContacts(data.contacts || []);
      setTotal(data.total ?? 0);
    } catch (err) {
      setError(
        err.message || "Could not load contacts. Make sure the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadContacts(query, sort);
    }, 180);
    return () => clearTimeout(timer);
  }, [query, sort, loadContacts]);

  useEffect(() => {
    if (!notice) return;
    const timer = setTimeout(() => setNotice(""), 3000);
    return () => clearTimeout(timer);
  }, [notice]);

  async function handleSave(payload, id) {
    setIsSubmitting(true);
    try {
      if (id !== null) {
        await updateContact(id, payload);
        setNotice("Contact updated.");
        setEditingContact(null);
      } else {
        await createContact(payload);
        setNotice("Contact added.");
      }
      await loadContacts(query, sort);
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete(id) {
    setDeletingId(id);
    setError("");
    try {
      await deleteContact(id);
      if (editingContact?.id === id) {
        setEditingContact(null);
      }
      setNotice("Contact deleted.");
      await loadContacts(query, sort);
    } catch (err) {
      setError(err.message || "Failed to delete contact.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1>Contact Manager</h1>
          <p className="subtitle">
            Add, search, edit, and validate contacts in one place.
          </p>
        </div>
        {notice && (
          <div className="toast" role="status">
            {notice}
          </div>
        )}
      </header>

      <main className="app-grid">
        <aside className="sidebar">
          <ContactForm
            editingContact={editingContact}
            onSave={handleSave}
            onCancelEdit={() => setEditingContact(null)}
            isSubmitting={isSubmitting}
          />
        </aside>

        <section className="content">
          <SearchBar
            query={query}
            onQueryChange={setQuery}
            sort={sort}
            onSortChange={setSort}
            total={total}
          />

          {error && (
            <div className="alert alert-error" role="alert">
              {error}
            </div>
          )}

          <ContactList
            contacts={contacts}
            loading={loading}
            query={query}
            editingId={editingContact?.id ?? null}
            deletingId={deletingId}
            onEdit={setEditingContact}
            onDelete={handleDelete}
          />
        </section>
      </main>
    </div>
  );
}
