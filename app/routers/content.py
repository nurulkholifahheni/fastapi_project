# app/routers/content.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, models, crud
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(prefix="/content", tags=["content"])

@router.get("", response_model=List[schemas.ContentOut])
def list_my_contents(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.list_my_content(db, current_user.id)

@router.post("", response_model=schemas.ContentOut, status_code=status.HTTP_201_CREATED)
def create_new_content(payload: schemas.ContentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_content(db, current_user.id, payload.title, payload.body)

@router.get("/{content_id}", response_model=schemas.ContentOut)
def get_content(content_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    c = crud.get_content_by_id(db, content_id)
    if not c or c.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Content not found")
    return c

@router.put("/{content_id}", response_model=schemas.ContentOut)
def update_content(content_id: int, payload: schemas.ContentUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    c = crud.get_content_by_id(db, content_id)
    if not c or c.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Content not found")
    return crud.update_content(db, c, payload.title, payload.body)

@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_content(content_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    c = crud.get_content_by_id(db, content_id)
    if not c or c.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Content not found")
    crud.delete_content(db, c)
    return
