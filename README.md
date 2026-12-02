# ffw-sh5-vision-teleop

## 진행 기록

### 12/2
- ai_worker(`fa17f6d`) 클론, `scene.xml` 로드 확인
- 베이스 자유관절 때문에 2초 뒤 약 15cm 낙하하는 현상 확인

### 12/3
- 모델 구조 분석: 관절 64개, 액추에이터 63개, body 81개, 자유관절 1개(`floating_base`, `base_link`)
- 양손 손 body(`hx5_d20_*_base`)에 기준 site 추가 (`left_hand_ref`, `right_hand_ref`)
- 자유관절 제거 후 `nq=63`, `nv=63`으로 고정 모델 생성 확인

## 원본과의 차이

- 원본 ai_worker XML은 수정하지 않고, 코드(MjSpec)에서 site 추가와 관절 제거를 수행합니다.

## 다음 계획

- 12/4: 원본 영상의 조종 방식 확인, 관련 논문 검토
- 12/5~6: mink 기반 한 팔 IK, 이후 양팔 + 자세 제약
- 12/7~: MediaPipe 손 추적 및 필터링

## 참고

- [ROBOTIS ai_worker](https://github.com/ROBOTIS-GIT/ai_worker)
- [mink](https://github.com/kevinzakka/mink)
- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)