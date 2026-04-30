from typing import Any
from datetime import date
import logging

from sqlalchemy import select

from db.connection import Base, SessionLocal, engine
from db.models.interaction import Interaction

Base.metadata.create_all(bind=engine)
logger = logging.getLogger(__name__)


def normalize_hcp_name(value: str) -> str:
    cleaned = " ".join((value or "").strip().split())
    cleaned = cleaned.replace("Dr.", "Dr").replace("dr.", "dr")
    return cleaned.lower()


def create_interaction(
    hcp_name: str,
    date_value: date,
    products_discussed: str,
    notes: str,
    summary: str,
    outcome: str = "",
) -> dict[str, Any]:
    normalized_hcp_name = normalize_hcp_name(hcp_name)
    logger.info(
        "DB create_interaction stored_hcp_name=%s normalized_hcp_name=%s db_url=%s table=%s",
        hcp_name,
        normalized_hcp_name,
        str(engine.url),
        Interaction.__tablename__,
    )
    with SessionLocal() as session:
        row = Interaction(
            hcp_name=normalized_hcp_name,
            date=date_value,
            products_discussed=products_discussed,
            notes=notes,
            summary=summary,
            outcome=outcome,
        )
        session.add(row)
        session.commit()
        session.refresh(row)
        return _to_dict(row)


def get_interaction_by_id(interaction_id: str) -> dict[str, Any] | None:
    logger.info("DB get_interaction_by_id id=%s", interaction_id)
    with SessionLocal() as session:
        row = session.get(Interaction, interaction_id)
        return _to_dict(row) if row else None


def update_interaction(interaction_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
    logger.info("DB update_interaction id=%s fields=%s", interaction_id, list(updates.keys()))
    with SessionLocal() as session:
        row = session.get(Interaction, interaction_id)
        if row is None:
            return None
        allowed_fields = {"hcp_name", "date", "products_discussed", "notes", "summary", "outcome"}
        for key, value in updates.items():
            if key in allowed_fields and value is not None:
                if key == "date" and isinstance(value, str):
                    value = date.fromisoformat(value)
                if key == "hcp_name" and isinstance(value, str):
                    value = normalize_hcp_name(value)
                setattr(row, key, value)
        session.commit()
        session.refresh(row)
        return _to_dict(row)


def delete_interaction(interaction_id: str) -> bool:
    logger.info("DB delete_interaction id=%s", interaction_id)
    with SessionLocal() as session:
        row = session.get(Interaction, interaction_id)
        if row is None:
            return False
        session.delete(row)
        session.commit()
        return True


def get_hcp_interactions(hcp_name: str) -> list[dict[str, Any]]:
    queried_hcp_name = hcp_name
    normalized_hcp_name = normalize_hcp_name(queried_hcp_name)
    logger.info(
        "DB get_hcp_interactions queried_hcp_name=%s normalized_hcp_name=%s db_url=%s table=%s",
        queried_hcp_name,
        normalized_hcp_name,
        str(engine.url),
        Interaction.__tablename__,
    )
    with SessionLocal() as session:
        stmt = (
            select(Interaction)
            .where(Interaction.hcp_name == normalized_hcp_name)
            .order_by(Interaction.created_at.desc())
        )
        logger.info("DB final_sql_query=%s", stmt)
        rows = session.scalars(stmt).all()
        logger.info("DB rows_returned=%s", len(rows))
        logger.info(
            "DB stored_normalized_hcp_name=%s queried_normalized_hcp_name=%s",
            [row.hcp_name for row in rows[:3]],
            normalized_hcp_name,
        )
        return [_to_dict(item) for item in rows]


def _to_dict(row: Interaction) -> dict[str, Any]:
    return {
        "id": row.id,
        "hcp_name": row.hcp_name,
        "date": row.date.isoformat(),
        "products_discussed": row.products_discussed,
        "notes": row.notes,
        "summary": row.summary,
        "outcome": row.outcome,
        "created_at": row.created_at.isoformat(),
    }
