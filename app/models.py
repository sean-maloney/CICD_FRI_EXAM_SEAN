from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from typing import Optional

class Base(DeclarativeBase):
    pass

class AuthorDB(Base):
    __tablename__="Authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100),nullable=False)
    email: Mapped[str] = mapped_column(unique=True,nullable=False)
    year_started: Mapped[int] = mapped_column(Integer,nullable=False)
    books:Mapped[List["BooksDB"]] = relationship(back_populates="owner",cascade="all,delete-orphan")

class BooksDB(Base):
    __tablename__ = "Books"
    book_id:Mapped[int] = mapped_column(primary_key=True)
    title:Mapped[str] = mapped_column(String,nullable=False)
    pages:Mapped[int] = mapped_column(Integer,nullable=False)
    owner_id:Mapped[int]=mapped_column(ForeignKey("Author.id",ondelete="CASCADE"),nullable=False)
    owner:Mapped["AuthorDB"]=relationship(back_populates="books")

