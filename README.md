# pets3d - ffree 영어 반려동물 3D 쇼츠 제작 꾸러미
1. voice.json 에 대본 -> 브랜치 pets3d/voice 에 voice_job.py, voice.json, .github/workflows/voice.yml push -> 결과 브랜치 pets3d-voice-out (mp3 + 단어 시각)
2. pet.py = 강아지 모델(색 6종, 귀 2종)과 자세 함수 pose(). spin.py = 1편 장면(A~G). 새 편은 spin.py 를 복사해 CUTS 와 build() 를 바꾼다.
3. 시험 그림: python spin.py "[12,70,230]" out 35 12   (bpy==5.3.1, Python 3.13)
4. job.json(pct, samples, crf) -> 브랜치 pets3d/render push -> 서버 20대 -> pets3d-render-out/base.mp4
   50%/8샘플은 약 5분, 100%/24샘플은 약 30분 안팎.
5. python post.py base.mp4 out.mp4 = 자막 + 숫자 + 효과음. 편마다 spin_time.py 처럼 시각 파일을 만든다.
글꼴 Baloo 2 (OFL).
