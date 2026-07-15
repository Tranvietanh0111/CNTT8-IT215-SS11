from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()
DATABASE_URL = "mysql+pymysql://root:vanhdzpro2@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine
)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_time():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")

class ParkingSlot(Base):
    __tablename__ = "parking_slots"
    id = Column(Integer, primary_key=True, index=True)
    slot_code = Column(String(50), unique=True, nullable=False)
    zone_name = Column(String(255), nullable=False)
    max_weight = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)

class ParkingSlotCreate(BaseModel):
    slot_code: str
    zone_name: str = Field(min_length=3)
    max_weight: int = Field(gt=0)
    is_available: bool = True

@app.post("/parking-slots")
def add_parking_slot(slot: ParkingSlotCreate, db: Session = Depends(get_db)):
    try:
        new_slot = ParkingSlot(
            slot_code=slot.slot_code,
            zone_name=slot.zone_name,
            max_weight=slot.max_weight,
            is_available=slot.is_available
        )
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        
        return {
            "statusCode": 201,
            "message": "Thêm vị trí đỗ xe thành công",
            "error": None,
            "data": {
                "id": new_slot.id,
                "slot_code": new_slot.slot_code,
                "zone_name": new_slot.zone_name,
                "max_weight": new_slot.max_weight,
                "is_available": new_slot.is_available
            },
            "path": "/parking-slots",
            "timestamp": get_time()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail={
                "statusCode": 400,
                "message": "Mã vị trí đỗ đã tồn tại hoặc dữ liệu sai",
                "error": "Bad Request",
                "data": None,
                "path": "/parking-slots",
                "timestamp": get_time()
            }
        )

@app.get("/parking-slots")
def get_all_slots(db: Session = Depends(get_db)):
    slots = db.query(ParkingSlot).all()
    return {
        "statusCode": 200,
        "message": "lấy danh sách thành công",
        "error": None,
        "data": slots,
        "path": "/parking-slots",
        "timestamp": get_time()
    }

@app.get("/parking-slots/{slot_id}")
def get_slot_detail(slot_id: int, db: Session = Depends(get_db)):
    slot = db.query(ParkingSlot).filter(ParkingSlot.id == slot_id).first()
    
    if slot is None:
        raise HTTPException(
            status_code=404,
            detail={
                "statusCode": 404,
                "message": "Parking slot not found",
                "error": "Not Found",
                "data": None,
                "path": f"/parking-slots/{slot_id}",
                "timestamp": get_time()
            }
        )
        
    return {
        "statusCode": 200,
        "message": "lấy thành công",
        "error": None,
        "data": slot,
        "path": f"/parking-slots/{slot_id}",
        "timestamp": get_time()
    }