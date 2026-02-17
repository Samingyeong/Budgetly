# .env 파일 설정 가이드

## ⚠️ 중요: FIREBASE_PRIVATE_KEY 형식

`.env` 파일에서 여러 줄 문자열을 처리할 때는 특별한 주의가 필요해요.

### ❌ 잘못된 형식 (파싱 오류 발생)

```env
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC...
-----END PRIVATE KEY-----"
```

이렇게 여러 줄로 작성하면 `python-dotenv`가 파싱하지 못해요.

### ✅ 올바른 형식 1: 한 줄로 작성 (권장)

```env
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC...\n-----END PRIVATE KEY-----\n"
```

**중요**: 
- 전체 키를 **한 줄**로 작성
- 줄바꿈 부분에 `\n` 사용
- 따옴표로 감싸기

### ✅ 올바른 형식 2: Base64 인코딩 (대안)

만약 한 줄로 작성하기 어렵다면, Python 스크립트로 변환할 수 있어요:

```python
import base64

# JSON 파일에서 private_key 읽기
with open('firebase-key.json', 'r') as f:
    import json
    data = json.load(f)
    private_key = data['private_key']
    
# Base64로 인코딩
encoded = base64.b64encode(private_key.encode()).decode()
print(encoded)
```

그리고 .env에서:
```env
FIREBASE_PRIVATE_KEY_B64=<인코딩된_값>
```

하지만 이 방법은 코드 수정이 필요해요.

---

## 📝 완전한 .env 파일 예시

```env
# 앱 기본 설정
APP_NAME=Budget Management API
APP_VERSION=1.0.0
DEBUG=True

# Firebase 설정
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk-xxxxx@your-project.iam.gserviceaccount.com
FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com

# Azure OCR 설정
AZURE_OCR_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
AZURE_OCR_KEY=your-azure-ocr-key

# CORS 설정
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080,http://localhost:5173

# JWT 설정
JWT_SECRET_KEY=your-very-secure-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
```

---

## 🔧 FIREBASE_PRIVATE_KEY 변환 방법

### 방법 1: 수동 변환 (간단)

1. Firebase에서 다운로드한 JSON 파일 열기
2. `private_key` 값 복사
3. 텍스트 에디터에서 모든 줄바꿈을 `\n`으로 변경
4. 한 줄로 만들기

**예시**:
```
원본 (JSON):
"-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC...\n-----END PRIVATE KEY-----\n"
```

이미 JSON에 `\n`이 포함되어 있으므로, 그대로 복사해서 사용하면 돼요!

### 방법 2: Python 스크립트 사용

```python
import json

# Firebase JSON 파일 읽기
with open('firebase-key.json', 'r') as f:
    data = json.load(f)
    private_key = data['private_key']
    
# .env 형식으로 출력
print(f'FIREBASE_PRIVATE_KEY="{private_key}"')
```

이 스크립트를 실행하면 올바른 형식으로 출력돼요.

---

## ✅ 검증 방법

.env 파일을 저장한 후, 다음 명령으로 확인할 수 있어요:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('OK' if os.getenv('FIREBASE_PRIVATE_KEY') else 'FAIL')"
```

"OK"가 출력되면 정상적으로 로드된 거예요.

---

## 🚨 주의사항

1. **따옴표 필수**: `FIREBASE_PRIVATE_KEY`는 반드시 따옴표로 감싸야 해요
2. **한 줄 작성**: 여러 줄로 작성하면 파싱 오류가 발생해요
3. **\n 유지**: 줄바꿈은 `\n`으로 표현해야 해요
4. **공백 주의**: 키 값 앞뒤에 불필요한 공백이 없어야 해요
