# Play 스토어 배포 공용 워크플로

`.github/workflows/android-play-release.yml`을 다른 안드로이드 저장소에서 불러 쓴다. Gradle에 서명 설정을 넣지 않아도 된다. 서명은 빌드가 끝난 뒤 워크플로가 한다.

## 앱을 추가할 때

1. Play Console의 "사용자 및 권한"에서 배포용 서비스 계정에 그 앱의 출시 권한을 준다.
2. 시크릿을 등록한다. 비밀번호는 실행 중에 직접 입력한다.
   ```
   android/play-release/setup-secrets.sh <owner/repo> <접두사> <keystore.jks> <서비스계정.json>
   ```
3. 앱 저장소에 호출용 워크플로를 둔다. 예시는 `Android-Jetpack-Compose`의 `plove-release.yml`이다.

앱이 Play에 한 번도 올라간 적이 없으면 첫 버전은 Play Console에서 직접 올려야 한다.

## 배포할 때

1. `versionCode`와 `versionName`, 출시 노트를 고친다.
2. 태그를 푸시하면 내부 테스트에 올라간다. 태그의 버전과 `versionName`이 다르면 멈춘다.
3. 프로덕션은 앱 저장소의 워크플로를 `promote`로 실행한다. `completed`면 심사로 넘어가고, `draft`면 Play Console에서 직접 출시한다.
