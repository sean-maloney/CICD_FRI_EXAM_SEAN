from typing import Annotated, Optional
from pydantic import BaseModel, EmailStr, Field, StringConstraints, ConfigDict
from annotated_types import Ge,Le

AuthorNameStr = Annotated [str,StringConstraints(min_length=1, max_length=100)]
AuthorIdStr =  Annotated[str, StringConstraints(min_length = 1, max_length=100)]
AuthorYearStarted = Annotated[int, Ge(1900), Le(2100)] 
BookTitle = Annotated[str, StringConstraints(min_length=1, max_length=255)]
BookPages = Annotated[int, Ge(1), Le(10000)]

class AuthorCreate(BaseModel):
    name:AuthorNameStr
    email: EmailStr
    author_id: AuthorIdStr
    year_started: AuthorYearStarted

class Authorupdate(BaseModel):
    name: Optional[AuthorNameStr] = None
    email: Optional[EmailStr] = None
    author_id: Optional[AuthorIdStr] = None
    year_started: Optional[AuthorYearStarted] = None

class AuthorRead(BaseModel):
    model_config=configDict(from_attributes=True)
    id: int    
    name: AuthorNameStr
    email: EmailStr
    author_id: AuthorIdStr
    year_started: AuthorYearStarted

class AuthorReadWithBooks(AuthorRead):
    books: List[ProjectRead]=[]





class BookRead(BaseModel):
    model_config = configDict
    book_id = int
    title: BookTitle
    pages: BookPages

class BookCreate(BaseModel):
    title: BookTitle
    pages: BookPages
    owner_id: int

class BookCreateForAuthor(BaseModel):
    title: BookTitle
    pages: BookPages

class BookUpdate(BaseModel):
    title: Optional[BookTitle] = None
    pages: Optional[BookPages] = None
    owner_id: Optional[int] = None

class BookReadWithOwner(BookRead):
    owner:Optional["AuthorRead"] = None
    