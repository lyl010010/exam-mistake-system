from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Subject(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )

    mistakes: Mapped[list["Mistake"]] = relationship(back_populates="subject")


class Mistake(Base):
    __tablename__ = "mistakes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    subject_id: Mapped[int | None] = mapped_column(ForeignKey("subjects.id"))
    note: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )
    mastered: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)

    subject: Mapped[Subject | None] = relationship(back_populates="mistakes")
    images: Mapped[list["MistakeImage"]] = relationship(
        back_populates="mistake",
        cascade="all, delete-orphan",
    )
    mistake_tags: Mapped[list["MistakeTag"]] = relationship(
        back_populates="mistake",
        cascade="all, delete-orphan",
    )
    reviews: Mapped[list["Review"]] = relationship(
        back_populates="mistake",
        cascade="all, delete-orphan",
    )


class MistakeImage(Base):
    __tablename__ = "mistake_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    mistake_id: Mapped[int] = mapped_column(ForeignKey("mistakes.id"), nullable=False)
    file_path: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )

    mistake: Mapped[Mistake] = relationship(back_populates="images")


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )

    mistake_tags: Mapped[list["MistakeTag"]] = relationship(
        back_populates="tag",
        cascade="all, delete-orphan",
    )


class MistakeTag(Base):
    __tablename__ = "mistake_tags"

    mistake_id: Mapped[int] = mapped_column(
        ForeignKey("mistakes.id"),
        primary_key=True,
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id"),
        primary_key=True,
    )

    mistake: Mapped[Mistake] = relationship(back_populates="mistake_tags")
    tag: Mapped[Tag] = relationship(back_populates="mistake_tags")


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    mistake_id: Mapped[int] = mapped_column(ForeignKey("mistakes.id"), nullable=False)
    review_time: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(Text)
    mastered: Mapped[int | None] = mapped_column(Integer)

    mistake: Mapped[Mistake] = relationship(back_populates="reviews")
