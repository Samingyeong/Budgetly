# 🚀 Budgetly 로컬 실행 가이드

이 문서는 Budgetly 프로젝트를 로컬 환경에서 실행하는 방법을 안내합니다.

---

## 📋 사전 준비사항

### 필수 설치 프로그램
1. **Node.js 22.x** - [다운로드](https://nodejs.org/)
2. **Python 3.11 이상** - [다운로드](https://www.python.org/downloads/)
3. **pnpm** (패키지 매니저) - 설치 방법:
   ```bash
   npm install -g pnpm
   ```

### 필수 서비스 계정
1. **Firebase 프로젝트** - [Firebase Console](https://console.firebase.google.com/)
2. **Azure Document Intelligence** - [Azure Portal](https://portal.azure.com/)

---

## 🔧 백엔드 설정 및 실행

### 1단계: 백엔드 폴더로 이동
```bash
cd "C:\Users\samg2\Downloads\ossw-competition25-yee-main\002 Code\backend"
```

### 2단계: Python 가상환경 생성 및 활성화
```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화 (Windows)
venv\Scripts\activate

# 가상환경 활성화 (Linux/Mac)
# source venv/bin/activate
```

### 3단계: 의존성 설치
```bash
pip install -r requirements.txt
```

### 4단계: 환경 변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하세요:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

그리고 `.env` 파일을 열어서 다음 정보를 입력하세요:

#### Firebase 설정 방법
1. [Firebase Console](https://console.firebase.google.com/) 접속
2. 프로젝트 선택 → 프로젝트 설정 (톱니바퀴 아이콘)
3. "서비스 계정" 탭 클릭
4. "새 비공개 키 생성" 클릭하여 JSON 파일 다운로드
5. JSON 파일에서 다음 정보 추출:
   - `project_id` → `FIREBASE_PROJECT_ID`
   - `private_key` → `FIREBASE_PRIVATE_KEY` (전체 키를 따옴표 안에 넣고 `\n` 유지)
   - `client_email` → `FIREBASE_CLIENT_EMAIL`
   - Storage bucket 이름 → `FIREBASE_STORAGE_BUCKET` (보통 `프로젝트ID.appspot.com`)

#### Azure OCR 설정 방법
1. [Azure Portal](https://portal.azure.com/) 접속
2. "Document Intelligence" 리소스 생성
3. 리소스의 "키 및 엔드포인트" 메뉴에서:
   - 엔드포인트 URL → `AZURE_OCR_ENDPOINT`
   - 키1 또는 키2 → `AZURE_OCR_KEY`

#### JWT 시크릿 키 설정
```env
JWT_SECRET_KEY=your-very-secure-secret-key-here
```

### 5단계: 백엔드 서버 실행

```bash
# 방법 1: uvicorn 직접 실행 (권장)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 방법 2: Python으로 실행
python main.py
```

서버가 정상적으로 실행되면:
- ✅ API 문서 (Swagger): http://localhost:8000/docs
- ✅ API 문서 (ReDoc): http://localhost:8000/redoc
- ✅ 헬스 체크: http://localhost:8000/health

---

## 🎨 프론트엔드 설정 및 실행

### 1단계: 프론트엔드 폴더로 이동
```bash
cd "C:\Users\samg2\Downloads\ossw-competition25-yee-main\002 Code\frontend"
```

### 2단계: 의존성 설치
```bash
pnpm install
```

### 3단계: 환경 변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하세요:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

`.env` 파일을 열어서 백엔드 URL을 확인하세요:

```env
VITE_API_BASE_URL=http://localhost:8000
```

백엔드가 다른 포트에서 실행 중이라면 해당 포트로 변경하세요.

### 4단계: 개발 서버 실행
```bash
pnpm dev
```

서버가 정상적으로 실행되면:
- ✅ 프론트엔드: http://localhost:3000
- 브라우저가 자동으로 열립니다

---

## ✅ 실행 확인

### 백엔드 확인
1. 브라우저에서 http://localhost:8000/docs 접속
2. Swagger UI가 표시되면 정상 작동 중입니다
3. `/health` 엔드포인트를 테스트해보세요

### 프론트엔드 확인
1. 브라우저에서 http://localhost:3000 접속
2. 로그인 화면이 표시되면 정상 작동 중입니다

---

## 🔍 문제 해결

### 백엔드 문제

#### Firebase 초기화 실패
- `.env` 파일의 Firebase 설정이 올바른지 확인하세요
- `FIREBASE_PRIVATE_KEY`에 따옴표가 있고 `\n`이 포함되어 있는지 확인하세요
- Firebase 프로젝트에 Firestore와 Storage가 활성화되어 있는지 확인하세요

#### Azure OCR 오류
- `.env` 파일의 Azure 설정이 올바른지 확인하세요
- Azure Portal에서 Document Intelligence 리소스가 생성되어 있는지 확인하세요
- 엔드포인트 URL 끝에 `/`가 있는지 확인하세요

#### 포트 충돌
- 8000번 포트가 이미 사용 중이라면 다른 포트로 변경:
  ```bash
  uvicorn main:app --reload --host 0.0.0.0 --port 8001
  ```
- 프론트엔드의 `.env` 파일도 같은 포트로 변경하세요

### 프론트엔드 문제

#### API 연결 실패
- 백엔드 서버가 실행 중인지 확인하세요
- `.env` 파일의 `VITE_API_BASE_URL`이 올바른지 확인하세요
- 브라우저 개발자 도구(F12)의 Network 탭에서 에러를 확인하세요

#### 의존성 설치 오류
- Node.js 버전이 22.x인지 확인하세요
- `pnpm`이 설치되어 있는지 확인하세요
- 캐시 삭제 후 재설치:
  ```bash
  pnpm store prune
  rm -rf node_modules
  pnpm install
  ```

---

## 📝 참고사항

### 개발 모드
- 백엔드: 코드 변경 시 자동으로 재시작됩니다 (`--reload` 옵션)
- 프론트엔드: 코드 변경 시 자동으로 새로고침됩니다 (HMR)

### 프로덕션 빌드
```bash
# 프론트엔드 빌드
cd frontend
pnpm build

# 빌드된 파일은 dist/ 폴더에 생성됩니다
```

---

## 🆘 추가 도움말

문제가 계속 발생하면:
1. 백엔드 로그 확인 (터미널 출력)
2. 프론트엔드 콘솔 확인 (브라우저 F12)
3. Firebase/Azure 서비스 상태 확인

---

**Happy Coding! 🎉**
