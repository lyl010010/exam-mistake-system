from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app import models


def list_subjects(db: Session) -> list[models.Subject]:
    stmt = select(models.Subject).order_by(models.Subject.created_at.desc(), models.Subject.id.desc())
    return list(db.scalars(stmt))


def get_subject(db: Session, subject_id: int) -> models.Subject | None:
    return db.get(models.Subject, subject_id)


def get_subject_by_name(db: Session, name: str) -> models.Subject | None:
    stmt = select(models.Subject).where(models.Subject.name == name)
    return db.scalar(stmt)


def create_subject(db: Session, name: str) -> models.Subject:
    subject = models.Subject(name=name)
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


def delete_subject(db: Session, subject: models.Subject) -> None:
    for mistake in subject.mistakes:
        mistake.subject = None
    db.delete(subject)
    db.commit()


def list_tags(db: Session) -> list[models.Tag]:
    stmt = select(models.Tag).order_by(models.Tag.created_at.desc(), models.Tag.id.desc())
    return list(db.scalars(stmt))


def get_tag(db: Session, tag_id: int) -> models.Tag | None:
    return db.get(models.Tag, tag_id)


def get_tag_by_name(db: Session, name: str) -> models.Tag | None:
    stmt = select(models.Tag).where(models.Tag.name == name)
    return db.scalar(stmt)


def create_tag(db: Session, name: str) -> models.Tag:
    tag = models.Tag(name=name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def delete_tag(db: Session, tag: models.Tag) -> None:
    db.delete(tag)
    db.commit()


def list_mistakes(
    db: Session,
    *,
    subject_id: int | None = None,
    tag_id: int | None = None,
) -> list[models.Mistake]:
    stmt = select(models.Mistake)

    if tag_id is not None:
        stmt = stmt.join(models.MistakeTag, models.MistakeTag.mistake_id == models.Mistake.id).where(
            models.MistakeTag.tag_id == tag_id
        )

    if subject_id is not None:
        stmt = stmt.where(models.Mistake.subject_id == subject_id)

    stmt = (
        stmt.options(
            selectinload(models.Mistake.subject),
            selectinload(models.Mistake.images),
            selectinload(models.Mistake.mistake_tags).selectinload(models.MistakeTag.tag),
            selectinload(models.Mistake.reviews),
        )
        # Keep the newest mistakes first on the homepage and filtered lists.
        .order_by(models.Mistake.created_at.desc(), models.Mistake.id.desc())
        .distinct()
    )
    return list(db.scalars(stmt))


def get_mistake(db: Session, mistake_id: int) -> models.Mistake | None:
    stmt = (
        select(models.Mistake)
        .options(
            selectinload(models.Mistake.subject),
            selectinload(models.Mistake.images),
            selectinload(models.Mistake.mistake_tags).selectinload(models.MistakeTag.tag),
            selectinload(models.Mistake.reviews),
        )
        .where(models.Mistake.id == mistake_id)
    )
    return db.scalar(stmt)


def get_tags_by_ids(db: Session, tag_ids: Sequence[int]) -> list[models.Tag]:
    if not tag_ids:
        return []
    stmt = select(models.Tag).where(models.Tag.id.in_(tag_ids)).order_by(models.Tag.id.asc())
    return list(db.scalars(stmt))


def create_mistake(
    db: Session,
    *,
    subject_id: int | None,
    note: str | None,
    source: str | None,
    image_paths: Sequence[str],
    tag_ids: Sequence[int],
) -> models.Mistake:
    mistake = models.Mistake(
        subject_id=subject_id,
        note=note,
        source=source,
    )
    db.add(mistake)
    db.flush()

    for image_path in image_paths:
        db.add(models.MistakeImage(mistake_id=mistake.id, file_path=image_path))

    unique_tag_ids = list(dict.fromkeys(tag_ids))
    for tag_id in unique_tag_ids:
        db.add(models.MistakeTag(mistake_id=mistake.id, tag_id=tag_id))

    db.commit()
    db.refresh(mistake)
    return get_mistake(db, mistake.id) or mistake


def update_mistake(
    db: Session,
    *,
    mistake: models.Mistake,
    subject_id: int | None,
    note: str | None,
    source: str | None,
    tag_ids: Sequence[int],
    image_paths: Sequence[str],
) -> models.Mistake:
    mistake.subject_id = subject_id
    mistake.note = note
    mistake.source = source

    for mistake_tag in list(mistake.mistake_tags):
        db.delete(mistake_tag)

    unique_tag_ids = list(dict.fromkeys(tag_ids))
    for tag_id in unique_tag_ids:
        db.add(models.MistakeTag(mistake_id=mistake.id, tag_id=tag_id))

    for image_path in image_paths:
        db.add(models.MistakeImage(mistake_id=mistake.id, file_path=image_path))

    db.commit()
    db.refresh(mistake)
    return get_mistake(db, mistake.id) or mistake


def delete_mistake_image(db: Session, image: models.MistakeImage) -> None:
    db.delete(image)
    db.commit()


def delete_mistake(db: Session, mistake: models.Mistake) -> None:
    db.delete(mistake)
    db.commit()


def create_review(
    db: Session,
    *,
    mistake_id: int,
    note: str | None,
    mastered: int,
) -> models.Review:
    mistake = db.get(models.Mistake, mistake_id)
    if mistake is None:
        raise ValueError("Mistake not found.")

    review = models.Review(
        mistake_id=mistake_id,
        note=note,
        mastered=mastered,
    )
    db.add(review)
    mistake.mastered = mastered
    db.commit()
    db.refresh(review)
    return review
