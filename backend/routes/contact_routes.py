from flask import Blueprint, current_app, jsonify, request

from services.contact_service import ContactService
from services.validators import ValidationError

contacts_bp = Blueprint("contacts", __name__, url_prefix="/api/contacts")


def _get_service() -> ContactService:
    return current_app.extensions["contact_service"]


def _get_json_body():
    if not request.is_json:
        raise ValidationError("Request Content-Type must be application/json.")
    data = request.get_json(silent=True)
    if data is None:
        raise ValidationError("Invalid or empty JSON body.")
    return data


@contacts_bp.route("", methods=["GET"])
def list_contacts():
    query = request.args.get("q", default="", type=str)
    sort = request.args.get("sort", default="name", type=str)
    result = _get_service().list_contacts(query=query, sort=sort)
    return jsonify(result), 200


@contacts_bp.route("/<int:contact_id>", methods=["GET"])
def get_contact(contact_id: int):
    contact = _get_service().get_contact(contact_id)
    return jsonify(contact), 200


@contacts_bp.route("", methods=["POST"])
def create_contact():
    payload = _get_json_body()
    contact = _get_service().create_contact(payload)
    return jsonify(contact), 201


@contacts_bp.route("/<int:contact_id>", methods=["PUT"])
def replace_contact(contact_id: int):
    payload = _get_json_body()
    contact = _get_service().update_contact(contact_id, payload, partial=False)
    return jsonify(contact), 200


@contacts_bp.route("/<int:contact_id>", methods=["PATCH"])
def update_contact(contact_id: int):
    payload = _get_json_body()
    contact = _get_service().update_contact(contact_id, payload, partial=True)
    return jsonify(contact), 200


@contacts_bp.route("/<int:contact_id>", methods=["DELETE"])
def delete_contact(contact_id: int):
    result = _get_service().delete_contact(contact_id)
    return jsonify(result), 200
