from src.service.auth_service import AuthService
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.schema.login_schema import loginRequest, loginResponse, otpVerificationRequest, forgottenPasswordRequest, resetPassword
from src.config.database import get_db
from src.utils.response import success_response, failure_response
from src.schema.user_schema import SignUpRequest


auth_router = APIRouter(prefix = "/auth", tags=["Authentication"])



@auth_router.post(
    path="/signup",
    response_model=None,
    status_code=201,
    summary= "Register a new user",
    description="This endpoint registers a new user into the system.",
    responses={
        201:{
            "description": "User registered successfully",
            "content": {
                "application/json":{
                    "example":{
                        "status": "success",
                        "message": "User registered successfully",
                        "data": {
                            "id": 1,
                            "username": "pizzamonger",
                            "email": "zikabereyi@gmail.com",
                            "phone_no": "6539087423",
                            "role": "user"
                        }
                    }
                }
            }
        },
        409:{
            "description": "Conflict - Email or username or username already exists",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "Email already exists please choose a different email adress",
                        "data": {}
                    }
                }
            }
        },
        500:{
            "description": "Internal Server Error",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "An unexpected error occured. Please try again later",
                        "data": {}
                    }
                }
            }
        }
    }
    )
async def sign_up(user_data: SignUpRequest, db:Session= Depends(get_db)):
    """Endpoint to register a new user"""
    try:
        new_user = await AuthService.create_user(user_data, db)
        user_response = {
            "username": new_user["username"],
            "email": new_user["email"],
            "phone_no": new_user["phone_no"],
            "role": new_user["role"]
        }
        return success_response(
            status_code = 201,
            message="user registered successfully",
            data = user_response
        )
    except Exception as e:
        return failure_response (
            status_code = 500,
            message = "An unexpected error occured. Please try again later"
        )

@auth_router.post(
    path="/verify-otp",
    response_model=None,
    status_code=200,
    summary="Verify OTP for email verification",
    description="This endpoint verifies the OTP provided by the user.",
    responses={
        200:{
            "description": "OTP verified successfully",
            "content":{
                "application/json":{
                    "example":{
                        "status": "success",
                        "message": "OTP verified successfully.",
                        "data": {}
                    }
                }
            }
        },
        400:{
            "description": "Invalid OTP or expired",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "Invalid OTP or expired.",
                        "data": {}
                    }
                }
            }
        },
        404:{
            "description": "User not found",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "User not found.",
                        "data": {}
                    }
                }
            }
        },
    }
)
def verification_otp(data: otpVerificationRequest, db:Session= Depends(get_db)):
    """Endpoint to verify the OTP provided by the user"""
    try:
        new_user = AuthService.verify_otp(db,data)

        return success_response(
            status_code = 200,
            message = "OTP verified successfully",
            data = {}
        )    
    except Exception as e:
        return failure_response(
            status_code=400,
            message = "Invalid OTP."
        )

@auth_router.post(
    path="/forgot_password",
    response_model=None,
    status_code=201,
    summary="To request a password reset",
    description = "This endpoint allows users to request to change their password if they forget it",
    responses={
        200:{
            "description": "Password reset sent succesfully",
            "content":{
                "application/json":{
                    "example":{
                        "status": "success",
                        "message": "Password reset sent successfully.",
                        "data": {}
                    }
                }
            }
        },
        400:{
            "description": "Password reset sent unsuccessfully",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "Password reset sent unsuccessfully. Do try again later.",
                        "data": {}
                    }
                }
            }
        },
        500:{
            "description": "Internal Server Error",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "An unexpected error occured. Try again later.",
                        "data": {}
                    }
                }
            }
        }
    }
)

async def forgot_password(passwordschema:forgottenPasswordRequest, db:Session=Depends(get_db)):
    """Endpoint for requesting a password reset"""
    try:
        forgotten_password = await AuthService.forgetpassword(db, passwordschema)
        return success_response(
            status_code = 200,
            message = "Password reset sent successfully",
            data = {"data":forgotten_password}
        )    
    except Exception as e:
        return failure_response(
            status_code=500,
            message = "Password reset sent unsuccessfully. Do try again later."
        )

@auth_router.put(
    path="/change_password",
    response_model=None,
    status_code=201,
    summary="To change a password",
    description = "This endpoint allows users to change their password.",
    responses={
        200:{
            "description": "Password changed successfully",
            "content":{
                "application/json":{
                    "example":{
                        "status": "success",
                        "message": "Password changed successfully.",
                        "data": {}
                    }
                }
            }
        },
        400:{
            "description": "Password change failed",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "Password change failed. Please try again later.",
                        "data": {}
                    }
                }
            }
        },
        500:{
            "description": "Internal Server Error",
            "content":{
                "application/json":{
                    "example":{
                        "status": "failure",
                        "message": "An unexpected error occured. Try again later.",
                        "data": {}
                    }
                }
            }
        }
    }
)


def change_password(passwordschema:resetPassword, db:Session=Depends(get_db)):
    """Endpoint for changing a password"""
    try:
        changed_password = AuthService.changepassword(db, passwordschema)
        return success_response(
            status_code = 200,
            message = "Password changed successfully",
            data = {"data":changed_password}
        )    
    except Exception as e:
        return failure_response(
            status_code=500,
            message = "Password change failed. Please try again later."
        )


@auth_router.post(
    path="/login",
    response_model = None,
    status_code=201,
    summary = "Login a user",
    description = "this endpoint generate an access token and a refresh token for login.",
    responses = {
        201:{
            "description": "Login successful",
            "content":{
                "application/json":{
                    "example":{
                        "status":"success",
                        "message":"User logged in successfully",
                        "data":{
                            "email": "zikabereyi@gmail.com",
                            "role": "user",
                            "access_token": "ddjffeluy5gjdbtjiplYO",
                            "refresh_token": "GBRHWHOyruiguryue"
                        }
                    }
                }
            }
        },
        409:{
            "description":"Bad creditials - Email or password is invalid",
            "content":{
                "application/json":{
                    "example":{
                        "status":"failure",
                        "message":"Email or password is invalid",
                        "data":{}
                    }
                }
            }
        },
        500:{
            "description":"Internal Server Error",
            "content":{
                "application/json":{
                    "example":{
                        "status":"failure",
                        "message":"An unexpected error occured. Please try again later.",
                        "data":{}
                    }
                }
            }
        }
    }
)
def login_user(Login_detail: loginRequest, db:Session=Depends(get_db)):
    """Endpoints for generating access and refresh token for users"""
    try:
        login = AuthService.login(db, Login_detail)
        response= success_response(
            status_code = 200,
            message = "User login successfully",
            data = {"details": login}
        )
        return response
    except Exception as e:
        return failure_response(
            status_code=500,
            message = "An unexpected error occured. Please try again"
        )