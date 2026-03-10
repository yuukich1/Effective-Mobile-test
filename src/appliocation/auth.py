
from datetime import datetime

from jwt import PyJWT
from loguru import logger
from src.core.config import settings
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork
from fastapi import Depends, HTTPException
from src.core.security import verify_password, oauth2_scheme

class AuthService:

    async def login(self, email: str, password: str, uow: SQLAlchemyUnitOfWork):
        async with uow:
            user = await uow.users.get_by_email(email)
            if not user or not verify_password(password, user.password) or not user.is_active:
                raise HTTPException(status_code=401, detail='Invalid credentials')
            access_token, refresh_token = self.generate_access_token(user.id, user.email, user.role), self.generate_refresh_jwt(user.id, user.email, user.role)
            await self.create_refresh_in_db(refresh_token, user.id, uow)
            return {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'type': 'bearer'
            }
        
    async def refresh(self, refresh_token: str, uow: SQLAlchemyUnitOfWork):
        async with uow:
            user = await uow.users.get_by_refresh_token(refresh_token)
            if not user: 
                raise HTTPException(status_code=401)
            await uow.refresh_token.delete_by_refresh_token(refresh_token)
            access_token, refresh_token = self.generate_access_token(user.id, user.email, user.role), self.generate_refresh_jwt(user.id, user.email, user.role)
            await self.create_refresh_in_db(refresh_token, user.id, uow)
            return {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'type': 'bearer'
            }
        
    async def exit(self, user_id: int, uow: SQLAlchemyUnitOfWork):
        async with uow:
            user = await uow.users.get(user_id)
            if not user: 
                raise HTTPException(status_code=404)
            await uow.refresh_token.delete_by_user_id(user_id)
            await uow.commit()
            return


    async def get_user_by_jwt(self, token: str = Depends(oauth2_scheme)):
        logger.debug("get_admin_by_jwt called (token not logged)")
        user_data = await self.__decode_jwt(token)
        return user_data    
        
    async def get_admin_by_jwt(self, token: str = Depends(oauth2_scheme)):
        logger.debug("get_admin_by_jwt called (token not logged)")
        user_data = await self.__decode_jwt(token)
        if user_data.get('role') != 'admin':
            logger.warning(
                f"get_admin_by_jwt: access denied for user_id='{user_data.get('user_id')}', insufficient role")
            raise HTTPException(status_code=403)
        logger.info(f"get_admin_by_jwt: admin access granted for user_id='{user_data.get('user_id')}'")
        return user_data

    def _create_payload(self, user_id: int, email: str, role: str, expires):
        payload = {
            "exp": expires,
            'user_id': user_id,
            "email": email,
            'role': role, 
        }
        logger.debug(
            f"_create_payload: user_id='{user_id}', email='{email}', exp={expires}")
        return payload
    
    def expires_time(self, expires):
        expire_time = datetime.utcnow() + expires
        logger.debug(f"expires_time: computed expire timestamp: {int(expire_time.timestamp())}")
        logger.debug(f"expires_time: current utc timestamp: {int(datetime.utcnow().timestamp())}")
        return expire_time
    
    def _encode_jwt(self, payload: dict, key):
        logger.debug(f"_encode_jwt: encoding payload for email='{payload.get('username')}'")
        token = PyJWT().encode(payload=payload, key=key, algorithm=settings.algorithm)
        logger.debug(f"_encode_jwt: token encoded (value not logged)")
        return token
    
    def generate_access_token(self, user_id: int, email: str, role: str):
        logger.debug(f"generate_access_jwt called for username='{email}'")
        payload = self._create_payload(user_id, email, role, self.expires_time(settings.exp))
        token = self._encode_jwt(payload, settings.secret)
        logger.debug(f"generate_access_jwt: access token generated for email='{email}' (not logged)")
        return token
    
    def generate_refresh_jwt(self, user_id: int, email: str, role: str):
        logger.debug(f"generate_refresh_jwt called for email='{email}'")
        payload = self._create_payload(user_id, email, role, self.expires_time(settings.exp_refresh))
        token = self._encode_jwt(payload, settings.secret)
        logger.debug(f"generate_refresh_jwt: refresh token generated for email='{email}' (not logged)")
        return token

    async def create_refresh_in_db(self, refresh: str, user_id: int, uow: SQLAlchemyUnitOfWork):
        await uow.refresh_token.create({'refresh_token': refresh, 'user_id': user_id})
        await uow.commit()

    async def __decode_jwt(self, token: str):
        logger.debug("_decode_jwt called (token not logged)")
        try:
            data = PyJWT().decode(token, key=settings.secret, algorithms=[settings.algorithm])
            if not data:
                logger.warning("_decode_jwt: decoded payload empty")
                raise HTTPException(status_code=401)
            logger.debug(f"_decode_jwt: decoded payload for username='{data.get('username')}'")
            return data
        except Exception as e:
            logger.exception(f"_decode_jwt: failed to decode token: {e}")
            raise HTTPException(status_code=401)