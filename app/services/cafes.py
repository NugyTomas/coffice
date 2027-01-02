from sqlalchemy import select

from app.extensions import db
from app.models import Cafe


def get_cafes_by_status(status):
    stmt = select(Cafe).where(Cafe.status == status).order_by(Cafe.created_at.asc())
    return db.session.scalars(stmt).all()
