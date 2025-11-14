# app/main.py
from typing import Optional

from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from app.database import engine, SessionLocal
from app.models import Base, AuthorDB, BooksDB
from app.schemas import AuthorCreate,AuthorRead,AuthorUpdate,AuthorReadWithBooks,BookRead,BookCreate,BookCreateForAuthor,BookUpdate,BookReadWithOwner

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (dev/exam). Prefer Alembic in production.
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except:
        db.rollback()
        raise
    finally:
        db.close()


# ---- Health ----
@app.get("/health")
def health():
    return {"status": "ok"}

def commit_or_rollback(db:Session,error_msg:str):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail = error_msg)

app.post("/api/books",response_model=BookRead,status_code=201)
def create_book(book:BookCreate,db:Session=Depends(get_db)):
    book=db.get(BooksDB,book.owner_id)
    if not book:
        raise HTTPException(status_code=404,detail="Book not found")

    book = BooksDB(
        title = book.title,
        pages = book.pages
    )

    db.add(book)
    try:
        db.commit()
        db.refresh(book)
    except IndentationError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project Creation Failed")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unexpected: {e!s}")
    return BookRead.model_validate(book)


@app.put("/api/books/{book_id}", response_model=BookRead)
def update_book(book_id:int,updated:BookCreate,db:Session=Depends(get_db)):
    book = db.query(BooksDB).filter(BooksDB.book_id == book_id).first()
    if not book:
        raise HTTPException(status_code=404,detail="Book not found")
    book.title = updated.title
    book.pages= updated.pages
    book.owner_id = updated.owner_id
    try:
        db.commit()
        db.refresh(book)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="book already exists or owner invalid")
    return book


@app.get("api/books", response_model=list[BookRead])
def list_books(db:Session = Depends(get_db)):
    stmt=select(BooksDB).order_by(BooksDB.book_id)
    return db.execute(stmt).scalars().all()


app.get("api/books/{book_id}",response_model=BookReadWithOwner)
def get_book_with_owner(book_id:int,db:Session=Depends(get_db)):
    stmt=(
        select(BooksDB)
        .where(BooksDB.book_id ==book_id)
        .options(selectinload(BooksDB.owner))
    )
    book=db.execute(stmt).scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404,detail="book not found")
    return book



@app.post("api/authors/{author_id}/books",response_class=list[BookRead])
def get_author_books(author_id:int,db:Session=Depends(get_db)):
    stmt = select(BooksDB).where(BooksDB.owner_id==author_id)
    result = db.execute(stmt)
    rows=result.scalars().all()
    return rows

@app.post("api/authors/{author_id}", response_model=BookRead,status_code=201)
def create_author_book(author_id:int,book:BookCreateForAuthor,db:Session=Depends(get_db)):
    author=db.get(AuthorDB,author_id)
    if not author:
        raise HTTPException(status_code=404,detail="author not found")
    book = BooksDB(
        title: book.title,
        pages: book.pages,
        owner_id = author_id
    )
    db.add(book)
    commit_or_rollback(db,"pbook creation failed")
    db.refresh(book)
    return book

@app.get("/api/authors/{author_id}",response_model=AuthorRead)
def get_author(author_id:int,db:Session=Depends(get_db)):
    author=db.get(AuthorDB, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="user not found")
    return author

@app.get("/api/authors",response_model=AuthorRead)
def list_authors(db:Session=Depends(get_db)):
    stmt = select(AuthorDB).order_by(AuthorDB.id)
    result = db.execute(stmt)
    authors = result.scalars().all()
    return authors

@app.post("/api/authors",response_model=AuthorRead,status_code=status.HTTP_201_CREATED)
def add_author(payload:AuthorCreate,db:Session=Depeneds(get_db))
    author=AuthorDB(**payload.model_dump())
    db.add(author)
    try: 
        db.commit()
        db.refresh(author)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="author already exists")
    return author

@app.put("/api/author/{author_id}",response_model=AuthorRead)



