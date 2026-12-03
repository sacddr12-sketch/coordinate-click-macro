좌표 클릭 매크로 - Windows 11 64비트

GitHub 계정만 있으면 PC에 Python을 설치하지 않고 EXE를 빌드할 수 있습니다.
Python은 GitHub의 Windows 빌드 컴퓨터에서만 임시로 사용됩니다.

1. GitHub에서 New repository를 눌러 새 저장소를 만드세요.
   이름 예시: coordinate-click-macro
   Public 또는 Private 모두 가능합니다.
2. 저장소 화면에서 Add file > Upload files를 누릅니다.
3. 이 ZIP을 PC에서 압축 해제한 뒤, 안의 app.py, requirements.txt, README_KO.txt와
   .github 폴더를 포함한 파일들을 업로드합니다.
   중요: .github 폴더 안의 workflows/build.yml도 업로드해야 자동 빌드됩니다.
4. Commit changes를 누릅니다.
5. 저장소의 Actions 탭을 누릅니다.
6. 왼쪽의 Build Windows EXE 워크플로를 선택합니다.
7. Run workflow > Run workflow를 누릅니다.
8. 작업이 완료되면 초록색 체크가 표시됩니다.
9. 완료된 작업을 클릭하고 아래 Artifacts에서
   coordinate-click-macro-windows11을 다운로드합니다.
10. ZIP 압축을 풀면 coordinate_click_macro.exe가 있습니다.

사용할 때는 Python 설치나 인터넷 연결이 필요하지 않습니다.
Windows SmartScreen 경고가 나타날 수 있습니다. 출처를 확인한 본인 빌드 파일일 때만
파일 속성과 출처를 확인한 후 실행하세요.

사용법:
- 화면에서 좌표 추가: 프로그램이 숨겨지면 목표 위치를 클릭
- 팝업 이미지 등록: 팝업이 보이는 화면의 스크린샷/잘라낸 이미지를 선택
- 이미지가 화면에 나타나면 자동 정지
- 반복 횟수 0은 무한 반복
- F12 긴급 정지
- 좌표 추가는 실제 화면에 클릭 1회가 발생합니다.
