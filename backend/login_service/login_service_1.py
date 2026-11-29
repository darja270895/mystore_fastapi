from backend.login_service.login_schemas_1 import (
    Register, 
    LoginRequest, 
    TokenInfo, 
    VerifyTokenRequest, 
    VerifyTokenResponce, 
    HealthResponse
    )


class LoginService():
    def __init__(self, connection, hasher):
        ...


    def register(self, data, **kwargs):
        """New User account creation """
        


    def login(self, data, **kwargs):
        ...


    def verify(self, token, **kwargs):
        """data from request + token from header)"""


    def get_current_user(self, token):
        return user_obj
