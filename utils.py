from fastapi import HTTPException
from sqlalchemy.orm import Session

def get_or_404(db: Session, model, item_id: int, message: str):
    item = db.get(model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail=message)
    return item