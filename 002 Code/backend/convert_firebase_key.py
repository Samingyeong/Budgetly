"""
Firebase JSON 키 파일을 .env 형식으로 변환하는 스크립트

사용법:
1. Firebase Console에서 서비스 계정 키 JSON 파일 다운로드
2. 이 스크립트 실행: python convert_firebase_key.py
3. JSON 파일 경로 입력
4. 출력된 값을 .env 파일에 복사
"""

import json
import os
from pathlib import Path


def convert_firebase_key(json_path: str):
    """Firebase JSON 키 파일을 .env 형식으로 변환"""
    
    if not os.path.exists(json_path):
        print(f"❌ 파일을 찾을 수 없습니다: {json_path}")
        return
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 필수 필드 확인
        required_fields = ['project_id', 'private_key', 'client_email']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            print(f"❌ 필수 필드가 없습니다: {', '.join(missing_fields)}")
            return
        
        print("\n✅ Firebase 키 변환 완료!\n")
        print("=" * 60)
        print("다음 내용을 .env 파일에 복사하세요:")
        print("=" * 60)
        print()
        
        # .env 형식으로 출력
        print(f"FIREBASE_PROJECT_ID={data['project_id']}")
        print(f'FIREBASE_PRIVATE_KEY="{data["private_key"]}"')
        print(f"FIREBASE_CLIENT_EMAIL={data['client_email']}")
        
        # Storage bucket (일반적으로 project_id.appspot.com)
        storage_bucket = f"{data['project_id']}.appspot.com"
        print(f"FIREBASE_STORAGE_BUCKET={storage_bucket}")
        
        print()
        print("=" * 60)
        print("💡 참고: FIREBASE_PRIVATE_KEY는 이미 올바른 형식입니다!")
        print("   JSON 파일의 private_key 값은 이미 \\n이 포함되어 있어요.")
        print("=" * 60)
        
    except json.JSONDecodeError:
        print("❌ JSON 파일 형식이 올바르지 않습니다.")
    except Exception as e:
        print(f"❌ 오류 발생: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("Firebase 키 변환 스크립트")
    print("=" * 60)
    print()
    
    # 현재 디렉토리에서 JSON 파일 찾기
    current_dir = Path(".")
    json_files = list(current_dir.glob("*.json"))
    
    if json_files:
        print("📁 발견된 JSON 파일:")
        for i, file in enumerate(json_files, 1):
            print(f"  {i}. {file.name}")
        print()
    
    # 파일 경로 입력
    json_path = input("Firebase JSON 파일 경로를 입력하세요 (또는 Enter로 취소): ").strip()
    
    if not json_path:
        print("❌ 취소되었습니다.")
        exit(0)
    
    convert_firebase_key(json_path)
