from pydantic import BaseModel, Field

class Register(BaseModel):
    email: str = Field(min_length = 10, max_length=50)
    name: str = Field()
    password: str = Field(...)

class LoginRequest(BaseModel):
    """EmailStr requires email-validator to be installed. 
    The input string must be a valid email address, and the output is a simple string
    """
    email: EmailStr
    password: str  = Field(min_length=10)

class TokenInfo(BaseModel):
    access_token: str = ...
    token_type: str = ...
    expires_in: int = ...


class VerifyTokenRequest(BaseModel):
    """Used by other services (see backend/auth_client.py).
    Is being called by main app to verify the token.
    """
    token: str = Field(min_length=1)


class VerifyTokenResponce(BaseModel):
    """"""
    id: int
    email: str
    name: str

    model_config = {
        "from_attributes": True
    }


class HealthResponse(BaseModel):
    status: str
    service: str = "login"
    pod: str
    detail: str | None = None