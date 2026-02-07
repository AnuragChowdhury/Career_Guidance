from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, database
from .auth import get_db

router = APIRouter(
    prefix="/paths",
    tags=["paths"],
    responses={404: {"description": "Not found"}},
)

@router.post("/", response_model=schemas.CareerPath)
def create_path(path: schemas.CareerPathCreate, user_id: int, db: Session = Depends(get_db)):
    db_path = models.CareerPath(**path.dict(), user_id=user_id)
    db.add(db_path)
    db.commit()
    db.refresh(db_path)
    return db_path

@router.get("/", response_model=List[schemas.CareerPath])
def get_paths(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.CareerPath).filter(models.CareerPath.user_id == user_id).all()

@router.post("/{path_id}/branch", response_model=schemas.CareerPath)
def branch_path(path_id: int, name: str, db: Session = Depends(get_db)):
    original_path = db.query(models.CareerPath).filter(models.CareerPath.id == path_id).first()
    if not original_path:
        raise HTTPException(status_code=404, detail="Path not found")
    
    # Create new path linked to parent
    new_path = models.CareerPath(
        user_id=original_path.user_id,
        parent_path_id=path_id,
        name=name,
        description=f"Branched from {original_path.name}",
        status="active"
    )
    db.add(new_path)
    db.commit()
    db.refresh(new_path)
    
    # Copy nodes from parent to new path (optional, depending on logic)
    # For now, we start fresh or copy last node as starting point
    # Let's copy all nodes for continuity
    for node in original_path.nodes:
        new_node = models.CareerNode(
            path_id=new_path.id,
            type=node.type,
            title=node.title,
            data=node.data,
            position_x=node.position_x,
            position_y=node.position_y
        )
        db.add(new_node)
    
    db.commit()
    return new_path

@router.post("/{path_id}/nodes", response_model=schemas.CareerNode)
def add_node(path_id: int, node: schemas.CareerNodeCreate, db: Session = Depends(get_db)):
    db_node = models.CareerNode(**node.dict(), path_id=path_id)
    db.add(db_node)
    db.commit()
    db.refresh(db_node)
    return db_node

@router.get("/{path_id}", response_model=schemas.CareerPath)
def get_path(path_id: int, db: Session = Depends(get_db)):
    path = db.query(models.CareerPath).filter(models.CareerPath.id == path_id).first()
    if not path:
        raise HTTPException(status_code=404, detail="Path not found")
    return path
