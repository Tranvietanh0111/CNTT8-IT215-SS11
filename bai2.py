from sqlalchemy import create_engine, Column, Integer, String, Float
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

class SmartHomePlan(Base):
    __tablename__ = "smart_home_plans"
    id = Column(Integer, primary_key=True, index=True)
    plan_code = Column(String(50), unique=True, nullable=False)
    plan_name = Column(String(255), nullable=False)
    device_quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

class SmartHomePlanCreate(BaseModel):
    plan_code: str
    plan_name: str = Field(min_length=1)
    device_quantity: int = Field(gt=0)
    price: float = Field(gt=0)

@app.post("/smart-home-plans")
def add_smart_home_plan(plan: SmartHomePlanCreate, db: Session = Depends(get_db)):
    try:
        new_plan = SmartHomePlan(
            plan_code=plan.plan_code,
            plan_name=plan.plan_name,
            device_quantity=plan.device_quantity,
            price=plan.price
        )
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        
        return {
            "statusCode": 201,
            "message": "Thêm gói thiết bị thành công",
            "error": None,
            "data": {
                "id": new_plan.id,
                "plan_code": new_plan.plan_code,
                "plan_name": new_plan.plan_name,
                "device_quantity": new_plan.device_quantity,
                "price": new_plan.price
            },
            "path": "/smart-home-plans",
            "timestamp": get_time()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail={
                "statusCode": 400,
                "message": "Plan code already exists",
                "error": "Bad Request",
                "data": None,
                "path": "/smart-home-plans",
                "timestamp": get_time()
            }
        )

@app.get("/smart-home-plans")
def get_all_plans(db: Session = Depends(get_db)):
    plans = db.query(SmartHomePlan).all()
    return {
        "statusCode": 200,
        "message": "Lấy danh sách thành công",
        "error": None,
        "data": plans,
        "path": "/smart-home-plans",
        "timestamp": get_time()
    }

@app.get("/smart-home-plans/{plan_id}")
def get_plan_detail(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(SmartHomePlan).filter(SmartHomePlan.id == plan_id).first()
    
    if plan is None:
        raise HTTPException(
            status_code=404,
            detail={
                "statusCode": 404,
                "message": "Plan not found",
                "error": "Not Found",
                "data": None,
                "path": f"/smart-home-plans/{plan_id}",
                "timestamp": get_time()
            }
        )
        
    return {
        "statusCode": 200,
        "message": "Lấy chi tiết thành công",
        "error": None,
        "data": plan,
        "path": f"/smart-home-plans/{plan_id}",
        "timestamp": get_time()
    }