import React, { useEffect, useState } from "react";

const PHONE_ALLOWED_RE = /^\+?[\d\s\-().]+$/;
const EMAIL_RE = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/;

const EMPTY_FORM = {
  name: "",
  phone: "",
  email: "",
  notes: "",
};

function validateClient(form) {
  const errors = {};
  const name = form.name.trim();
  const phone = form.phone.trim();
  const email = form.email.trim();

  if (!name) {
    errors.name = "Name is required.";
  } else if (name.length < 2) {
    errors.name = "Name must be at least 2 characters.";
  }

  if (!phone) {
    errors.phone = "Phone number is required.";
  } else if (!PHONE_ALLOWED_RE.test(phone)) {
    errors.phone =
      "Use digits, spaces, dashes, parentheses, dots, or a leading '+'.";
  } else {
    const digits = phone.replace(/\D/g, "");
    if (digits.length < 7 || digits.length > 15) {
      errors.phone = "Phone number must contain 7 to 15 digits.";
    } else if (new Set(digits).size === 1) {
      errors.phone = "Please enter a valid phone number.";
    }
  }

  if (email && !EMAIL_RE.test(email)) {
    errors.email = "Please enter a valid email address.";
  }

  if (form.notes.length > 500) {
    errors.notes = "Notes must be at most 500 characters.";
  }

  return errors;
}

export default function ContactForm({
  editingContact,
  onSave,
  onCancelEdit,
  isSubmitting,
}) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");

  useEffect(() => {
    if (editingContact) {
      setForm({
        name: editingContact.name || "",
        phone: editingContact.phone || "",
        email: editingContact.email || "",
        notes: editingContact.notes || "",
      });
    } else {
      setForm(EMPTY_FORM);
    }
    setErrors({});
    setFormError("");
  }, [editingContact]);

  function handleChange(field) {
    return (e) => {
      const value = e.target.value;
      setForm((prev) => ({ ...prev, [field]: value }));
      if (errors[field]) {
        setErrors((prev) => ({ ...prev, [field]: "" }));
      }
      if (formError) setFormError("");
    };
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const clientErrors = validateClient(form);
    if (Object.keys(clientErrors).length > 0) {
      setErrors(clientErrors);
      return;
    }

    try {
      await onSave(
        {
          name: form.name.trim(),
          phone: form.phone.trim(),
          email: form.email.trim(),
          notes: form.notes.trim(),
        },
        editingContact?.id ?? null
      );
      if (!editingContact) {
        setForm(EMPTY_FORM);
      }
      setErrors({});
      setFormError("");
    } catch (err) {
      setFormError(err.message || "Could not save contact.");
      if (err.details && Object.keys(err.details).length > 0) {
        setErrors(err.details);
      }
    }
  }

  return (
    <section className="card form-card" aria-labelledby="form-heading">
      <div className="form-header">
        <h2 id="form-heading">
          {editingContact ? "Edit Contact" : "Add New Contact"}
        </h2>
        {editingContact && (
          <button
            type="button"
            className="btn btn-ghost"
            onClick={onCancelEdit}
            disabled={isSubmitting}
          >
            Cancel
          </button>
        )}
      </div>

      {formError && (
        <div className="alert alert-error" role="alert">
          {formError}
        </div>
      )}

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-group">
          <label htmlFor="name">
            Name <span className="required">*</span>
          </label>
          <input
            id="name"
            type="text"
            placeholder="e.g. Jane Doe"
            value={form.name}
            onChange={handleChange("name")}
            className={errors.name ? "input-error" : ""}
            autoComplete="name"
            disabled={isSubmitting}
          />
          {errors.name && <p className="field-error">{errors.name}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="phone">
            Phone <span className="required">*</span>
          </label>
          <input
            id="phone"
            type="tel"
            placeholder="e.g. +1 (555) 234-5678"
            value={form.phone}
            onChange={handleChange("phone")}
            className={errors.phone ? "input-error" : ""}
            autoComplete="tel"
            disabled={isSubmitting}
          />
          {errors.phone ? (
            <p className="field-error">{errors.phone}</p>
          ) : (
            <p className="field-hint">7–15 digits. Supports + country code.</p>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="email">Email (optional)</label>
          <input
            id="email"
            type="email"
            placeholder="e.g. jane@example.com"
            value={form.email}
            onChange={handleChange("email")}
            className={errors.email ? "input-error" : ""}
            autoComplete="email"
            disabled={isSubmitting}
          />
          {errors.email && <p className="field-error">{errors.email}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="notes">Notes (optional)</label>
          <textarea
            id="notes"
            rows={2}
            placeholder="Company, role, or reminder..."
            value={form.notes}
            onChange={handleChange("notes")}
            className={errors.notes ? "input-error" : ""}
            maxLength={500}
            disabled={isSubmitting}
          />
          {errors.notes && <p className="field-error">{errors.notes}</p>}
        </div>

        <button
          type="submit"
          className="btn btn-primary btn-block"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Saving..."
            : editingContact
              ? "Save Changes"
              : "Add Contact"}
        </button>
      </form>
    </section>
  );
}
