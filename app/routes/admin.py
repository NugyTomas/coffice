from flask import Blueprint, abort, render_template
from flask_login import current_user, login_required

from app.enums import CafeStatus
from app.services.cafes import get_cafes_by_status

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        abort(403)


@admin_bp.route("/cafes")
def cafes():
    return render_template(
        "admin/cafes.html",
        pending_cafes=get_cafes_by_status(CafeStatus.PENDING),
        approved_cafes=get_cafes_by_status(CafeStatus.APPROVED),
    )
