from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from jose import JWTError, jwt
from passlib.context import CryptContext
from src.core.config import settings
from src.core.firebase import firebase_client


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """인증 서비스"""

    def __init__(self):
        self.db = firebase_client.db
        self.collection = "users"

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """비밀번호 검증"""
        return pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        """비밀번호 해싱"""
        # bcrypt는 비밀번호를 72바이트로 제한
        # 하지만 스키마에서 이미 영문/숫자/특수문자만 허용하므로 72자 이하일 것
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            raise ValueError(
                f"비밀번호가 너무 깁니다. "
                f"bcrypt는 최대 72바이트까지만 지원합니다. "
                f"영문/숫자/특수문자 조합으로 최대 72자까지 사용 가능합니다."
            )
        return pwd_context.hash(password)

    def create_access_token(self, data: dict) -> str:
        """JWT 액세스 토큰 생성"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """JWT 토큰 디코딩"""
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            return payload
        except JWTError:
            return None

    async def register_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        사용자 회원가입

        Args:
            user_data: 사용자 정보 (email, password, name)

        Returns:
            생성된 사용자 정보

        Raises:
            Exception: 이메일 중복 또는 생성 실패
        """
        try:
            print(f"[AUTH] register_user 시작: email={user_data.get('email')}")
            print(f"[AUTH] Firebase DB 상태: {self.db is not None}")
            
            if not self.db:
                error_msg = "Firebase가 초기화되지 않았습니다. .env 파일의 Firebase 설정을 확인하세요."
                print(f"[AUTH] 에러: {error_msg}")
                raise Exception(error_msg)
            email = user_data["email"]
            password = user_data["password"]
            name = user_data.get("name", "")
            school = user_data.get("school")
            department = user_data.get("department")
            organizationType = user_data.get("organizationType")
            organizationSubType = user_data.get("organizationSubType")
            organizationName = user_data.get("organizationName")
            position = user_data.get("position")

            # 1. 이메일 중복 체크
            print(f"[AUTH] 이메일 중복 체크 시작: {email}")
            try:
                existing_users = self.db.collection(self.collection)\
                    .where("email", "==", email)\
                    .limit(1)\
                    .stream()
                
                existing_list = list(existing_users)
                print(f"[AUTH] 이메일 중복 체크 완료: {len(existing_list)}개 발견")
                
                if existing_list:
                    raise Exception("이미 존재하는 이메일입니다")
            except Exception as e:
                if "이미 존재하는 이메일" in str(e):
                    raise
                print(f"[AUTH] 이메일 중복 체크 중 에러: {e}")
                raise Exception(f"이메일 중복 확인 중 오류가 발생했습니다: {str(e)}")

            # 2. 비밀번호 해싱
            print(f"[AUTH] 비밀번호 해싱 시작 (길이: {len(password)}자, 바이트: {len(password.encode('utf-8'))}바이트)")
            try:
                hashed_password = self.get_password_hash(password)
                print(f"[AUTH] 비밀번호 해싱 완료")
            except ValueError as e:
                print(f"[AUTH] 비밀번호 해싱 실패: {e}")
                raise Exception(str(e))

            # 3. Firestore에 사용자 저장
            user_doc = {
                "email": email,
                "name": name,
                "hashed_password": hashed_password,
                "role": "user",
                "is_active": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            # 학교/학과/조직유형/직책 정보 추가
            if school:
                user_doc["school"] = school
            if department:
                user_doc["department"] = department
            if organizationType:
                user_doc["organizationType"] = organizationType
            if organizationSubType:
                user_doc["organizationSubType"] = organizationSubType
            if organizationName:
                user_doc["organizationName"] = organizationName
            if position:
                user_doc["position"] = position

            print(f"[AUTH] Firestore에 사용자 저장 시작")
            try:
                doc_ref = self.db.collection(self.collection).document()
                doc_ref.set(user_doc)
                print(f"[AUTH] Firestore에 사용자 저장 완료: {doc_ref.id}")
            except Exception as e:
                print(f"[AUTH] Firestore 저장 실패: {e}")
                import traceback
                traceback.print_exc()
                raise Exception(f"사용자 정보 저장 중 오류가 발생했습니다: {str(e)}")

            # 4. 응답 데이터 생성 (비밀번호 제외)
            user_doc["id"] = doc_ref.id
            del user_doc["hashed_password"]
            
            print(f"[AUTH] register_user 완료: user_id={user_doc['id']}")
            return user_doc

        except Exception as e:
            raise Exception(f"회원가입 실패: {str(e)}")

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        사용자 로그인

        Args:
            email: 사용자 이메일
            password: 비밀번호

        Returns:
            액세스 토큰과 사용자 정보

        Raises:
            Exception: 이메일/비밀번호 불일치 또는 계정 비활성화
        """
        try:
            # 1. Firestore에서 사용자 조회
            users = self.db.collection(self.collection)\
                .where("email", "==", email)\
                .limit(1)\
                .stream()

            user_doc = None
            user_id = None

            for doc in users:
                user_doc = doc.to_dict()
                user_id = doc.id
                break

            if not user_doc:
                raise Exception("이메일 또는 비밀번호가 일치하지 않습니다")

            # 2. 계정 활성화 상태 확인
            if not user_doc.get("is_active", True):
                raise Exception("비활성화된 계정입니다")

            # 3. 비밀번호 검증
            if not self.verify_password(password, user_doc["hashed_password"]):
                raise Exception("이메일 또는 비밀번호가 일치하지 않습니다")

            # 4. JWT 토큰 생성
            access_token = self.create_access_token({
                "sub": user_id,  # user_id를 sub에 저장
                "email": email,
                "role": user_doc.get("role", "user"),
                "organizationName": user_doc.get("organizationName"),
                "organizationType": user_doc.get("organizationType"),
                "school": user_doc.get("school"),
                "department": user_doc.get("department")
            })

            # 5. 응답 데이터 생성
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user_id,
                    "email": email,
                    "name": user_doc.get("name", ""),
                    "role": user_doc.get("role", "user")
                }
            }

        except Exception as e:
            raise Exception(f"로그인 실패: {str(e)}")

    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        사용자 ID로 사용자 정보 조회

        Args:
            user_id: 사용자 ID

        Returns:
            사용자 정보 (비밀번호 제외)
        """
        try:
            doc_ref = self.db.collection(self.collection).document(user_id)
            doc = doc_ref.get()

            if not doc.exists:
                return None

            user_data = doc.to_dict()
            user_data["id"] = doc.id

            # 비밀번호 제외
            if "hashed_password" in user_data:
                del user_data["hashed_password"]

            return user_data

        except Exception as e:
            print(f"사용자 조회 실패: {str(e)}")
            return None

    async def get_users_by_organization(self, organizationName: str) -> List[Dict[str, Any]]:
        """
        특정 자치기구의 모든 사용자 조회

        Args:
            organizationName: 조직 이름

        Returns:
            해당 조직의 사용자 목록
        """
        try:
            # 같은 조직의 사용자 조회
            users_ref = self.db.collection(self.collection)\
                .where("organizationName", "==", organizationName)\
                .stream()

            users = []
            for doc in users_ref:
                user_data = doc.to_dict()
                user_data["id"] = doc.id

                # 비밀번호 제외
                if "hashed_password" in user_data:
                    del user_data["hashed_password"]

                users.append(user_data)

            return users

        except Exception as e:
            print(f"조직 사용자 조회 실패: {str(e)}")
            raise Exception(f"조직 사용자 조회 실패: {str(e)}")

    async def get_all_organizations(self) -> List[Dict[str, Any]]:
        """
        모든 자치기구 목록 조회

        Returns:
            자치기구 목록 및 각 조직의 임원 정보
        """
        try:
            # 모든 사용자 조회
            users_ref = self.db.collection(self.collection).stream()

            # organizationName별로 그룹화
            organizations_map = {}

            for doc in users_ref:
                user_data = doc.to_dict()

                # organizationName이 있는 경우만 처리
                org_name = user_data.get("organizationName")
                if not org_name:
                    continue

                # 비밀번호 제외
                if "hashed_password" in user_data:
                    del user_data["hashed_password"]

                if org_name not in organizations_map:
                    organizations_map[org_name] = {
                        "name": org_name,
                        "organizationType": user_data.get("organizationType"),
                        "organizationSubType": user_data.get("organizationSubType"),
                        "school": user_data.get("school"),
                        "department": user_data.get("department"),
                        "officers": []
                    }

                # 임원 정보 추가
                organizations_map[org_name]["officers"].append({
                    "id": doc.id,
                    "name": user_data.get("name"),
                    "position": user_data.get("position"),
                    "email": user_data.get("email")
                })

            # 리스트로 변환
            organizations = list(organizations_map.values())

            return organizations

        except Exception as e:
            print(f"자치기구 목록 조회 실패: {str(e)}")
            raise Exception(f"자치기구 목록 조회 실패: {str(e)}")


auth_service = AuthService()
