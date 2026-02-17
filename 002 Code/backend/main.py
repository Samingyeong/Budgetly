from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
import warnings
from src.core.config import settings
from src.api.routes import budget, receipt, auth, expense, department, admin, data, report, public

# Firestore 경고 필터링 (기능에는 문제 없지만 경고 메시지가 출력됨)
warnings.filterwarnings("ignore", message="Detected filter using positional arguments")

# FastAPI 앱 초기화
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="NAVER Clover OCR을 활용한 조직예산 관리 API",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 검증 에러 핸들러 추가
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """요청 데이터 검증 실패 시 더 명확한 에러 메시지 반환"""
    errors = []
    
    # 필드 이름 한글 매핑
    field_names = {
        "email": "이메일",
        "password": "비밀번호",
        "name": "이름",
        "school": "학교",
        "department": "학과",
        "organizationType": "조직 유형",
        "organizationSubType": "조직 세부 유형",
        "organizationName": "조직명",
        "position": "직책"
    }
    
    for error in exc.errors():
        field_path = error["loc"]
        field_key = field_path[-1] if field_path else "unknown"
        field = ".".join(str(loc) for loc in field_path)
        
        # 한글 필드명 가져오기
        field_name_kr = field_names.get(field_key, field_key)
        
        message = error["msg"]
        error_type = error["type"]
        ctx = error.get("ctx", {})
        
        # 사용자 친화적인 메시지로 변환
        if error_type == "value_error.missing":
            message = f"{field_name_kr}을(를) 입력해주세요"
        elif error_type == "value_error.email":
            message = f"{field_name_kr} 형식이 올바르지 않습니다. 예: user@example.com"
        elif error_type == "value_error.str.regex":
            message = f"{field_name_kr} 형식이 올바르지 않습니다"
        elif "string_too_short" in error_type or "min_length" in error_type:
            min_len = ctx.get("min_length") or ctx.get("limit_value", 8)
            if field_key == "password":
                message = f"비밀번호는 최소 {min_len}자 이상 입력해주세요"
            else:
                message = f"{field_name_kr}은(는) 최소 {min_len}자 이상 입력해주세요"
        elif "string_too_long" in error_type or "max_length" in error_type:
            max_len = ctx.get("max_length") or ctx.get("limit_value", 100)
            if field_key == "password":
                message = f"비밀번호는 최대 {max_len}자까지 입력 가능합니다"
            else:
                message = f"{field_name_kr}은(는) 최대 {max_len}자까지 입력 가능합니다"
        elif error_type == "type_error.str":
            message = f"{field_name_kr}은(는) 문자여야 합니다"
        elif error_type == "type_error.integer":
            message = f"{field_name_kr}은(는) 숫자여야 합니다"
        else:
            # 기본 메시지 개선
            if field_key == "password":
                message = "비밀번호 형식이 올바르지 않습니다"
            else:
                message = f"{field_name_kr}: {message}"
        
        errors.append({
            "field": field_key,
            "field_kr": field_name_kr,
            "message": message,
            "type": error_type
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "입력한 정보를 확인해주세요",
            "message": "요청 데이터 검증에 실패했습니다",
            "errors": errors
        }
    )

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 또는 ["http://ec2-43-203-136-37.ap-northeast-2.compute.amazonaws.com:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록 - prefix는 각 라우터에 이미 정의되어 있음
app.include_router(auth.router)
app.include_router(budget.router)
app.include_router(receipt.router)
app.include_router(expense.router)
app.include_router(department.router)
app.include_router(admin.router)
app.include_router(data.router)
app.include_router(report.router)
app.include_router(public.router)


@app.get("/")
async def root():
    """API 루트 엔드포인트"""
    return {
        "message": "Budget Management API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
