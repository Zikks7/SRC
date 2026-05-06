from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Any, Dict, Optional

def success_response(status_code: int, message: str, data: Optional[Dict]=None):
    """Returns a JSON response for successful operations"""
    response_data = jsonable_encoder({
        "status": "success",
        "message": message,
        "data": data or {}
    })
    return JSONResponse(status_code=status_code, content=response_data)


def failure_response(status_code: int, message: str, data:Optional[Dict]=None):
    "Retuns a JSON response for failed operations"
    response_data = jsonable_encoder({
        "status": "failure",
        "message": message,
        "data": data or {}
    })
    return JSONResponse(status_code=status_code, content=response_data)