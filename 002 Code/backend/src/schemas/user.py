from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
import re


class UserBase(BaseModel):
    """사용자 기본 스키마"""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    school: Optional[str] = Field(None, max_length=200)
    department: Optional[str] = Field(None, max_length=200)
    organizationType: Optional[str] = Field(None, max_length=50)
    organizationSubType: Optional[str] = Field(None, max_length=50)
    organizationName: Optional[str] = Field(None, max_length=200)
    position: Optional[str] = Field(None, max_length=100)


class UserCreate(UserBase):
    """사용자 생성 스키마 (회원가입)"""
    password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """비밀번호 검증: 영문/숫자/특수문자만 허용, 8자 이상"""
        if len(v) < 8:
            raise ValueError('비밀번호는 최소 8자 이상 입력해주세요')
        
        # 한글 체크 (한글 유니코드 범위)
        if re.search(r'[가-힣]', v):
            raise ValueError('비밀번호는 영문, 숫자, 특수문자만 사용 가능합니다. 한글은 사용할 수 없습니다.')
        
        # 영문, 숫자, 특수문자만 허용하는 정규식
        # 영문 대소문자, 숫자, 특수문자만 허용
        if not re.match(r'^[a-zA-Z0-9!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?~`]+$', v):
            raise ValueError('비밀번호는 영문, 숫자, 특수문자만 사용 가능합니다')
        
        return v


class UserLogin(BaseModel):
    """사용자 로그인 스키마"""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """사용자 정보 수정 스키마"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    password: Optional[str] = Field(None, min_length=8, max_length=100)
    school: Optional[str] = Field(None, max_length=200)
    department: Optional[str] = Field(None, max_length=200)
    organizationType: Optional[str] = Field(None, max_length=50)
    organizationSubType: Optional[str] = Field(None, max_length=50)
    organizationName: Optional[str] = Field(None, max_length=200)
    position: Optional[str] = Field(None, max_length=100)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        """비밀번호 검증: 영문/숫자/특수문자만 허용, 8자 이상 (수정 시 선택적)"""
        if v is None:
            return v
        
        if len(v) < 8:
            raise ValueError('비밀번호는 최소 8자 이상 입력해주세요')
        
        # 한글 체크
        if re.search(r'[가-힣]', v):
            raise ValueError('비밀번호는 영문, 숫자, 특수문자만 사용 가능합니다. 한글은 사용할 수 없습니다.')
        
        # 영문, 숫자, 특수문자만 허용
        if not re.match(r'^[a-zA-Z0-9!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?~`]+$', v):
            raise ValueError('비밀번호는 영문, 숫자, 특수문자만 사용 가능합니다')
        
        return v


class UserResponse(UserBase):
    """사용자 응답 스키마"""
    id: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """토큰 응답 스키마"""
    access_token: str
    token_type: str = "bearer"
