# 태양코딩 홈페이지

`apps/apps.json`과 `apps/guides.json`에서 앱 정보와 사용법을 관리합니다.
`python3 -B tools/build_site.py`로 홈, 다운로드 목록, 앱별 안내, 업데이트 내역과 검색 메타데이터를 함께 생성합니다.

- 공식 스토어의 한국 공개 화면에서 확인한 항목만 public으로 표시합니다. 노출이 확인되지 않은 버전 번호는 쓰지 않습니다.
- 배포 내역에는 version, date(한국 시각), note를 기록합니다. 지난 버전은 같은 항목의 history 배열에 보존합니다.
- Mac 기본판은 공증을 검증한 ZIP을 downloads에 넣고 실제 파일의 URL과 SHA-256을 함께 갱신합니다. 플러스팩은 배포하지 않습니다.
- 개인정보처리방침은 운영체제별로 유지합니다. apps/privacy-links.json에 해당 안내를 등록합니다.
- 배포 후 공개 URL에서 두 ZIP을 다시 받아 해시와 앱 서명, 공증을 확인합니다.
