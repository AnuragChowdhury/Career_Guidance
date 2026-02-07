from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Enum
from sqlalchemy.orm import relationship, backref
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    paths = relationship("CareerPath", back_populates="user")

class CareerPath(Base):
    __tablename__ = "career_paths"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    parent_path_id = Column(Integer, ForeignKey("career_paths.id"), nullable=True) # For branching
    name = Column(String(100))
    description = Column(String(500), nullable=True)
    status = Column(String(20), default="active") # active, archived, merged
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="paths")
    nodes = relationship("CareerNode", back_populates="path")
    children = relationship("CareerPath", 
                          backref=backref("parent", remote_side=[id]),
                          uselist=True) # Child paths (branches)

class CareerNode(Base):
    __tablename__ = "career_nodes"
    id = Column(Integer, primary_key=True, index=True)
    path_id = Column(Integer, ForeignKey("career_paths.id"))
    type = Column(String(50)) # e.g., "education", "skill", "job", "milestone"
    title = Column(String(100))
    data = Column(JSON) # Flexible data storage for the node details
    position_x = Column(Integer, default=0) # For UI visualization
    position_y = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    path = relationship("CareerPath", back_populates="nodes")
