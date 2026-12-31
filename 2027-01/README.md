# 2027-01 세 편 (promise · stuck · excuse) 만들 때 쓴 파일과 점검 순서

최종 렌더 전
1. `python make_video.py check <이름>`: 엔진 기본 점검
2. `motion.py`: 순간 이동, 바닥 뚫림
3. `clipcheck.py <이름>`: 큰 동물 머리가 사람을 뚫고 지나가는 장면
4. `mixcheck.py`: 효과음이 단어를 가리는지 (큰 소리는 단어가 끝난 뒤로)
5. `blender -b --python tools/zfight.py -- <세트>` (bounce 폴더에서): 두 면이 딱 겹친 곳. 있으면 깜빡인다

최종 렌더 뒤 (완성본을 `final/<이름>.mp4`에 두고)
1. `qc.py <이름>`: 길이, 크기, 음량, 검은 화면, 멈춘 화면
2. `look.sh <이름> 4`: 0.25초 간격 전체 화면
3. `glitch.py`, `glitchsheet.py`: 한 장만 튀는 곳. 표에서 진짜 움직임인지 눈으로 본다
4. `doorglass.py`: 학교 문 유리 깜빡임
5. `asr.yml` + `asr.py`: 음성 인식기로 들려 주고 대본과 비교

몇 장만 다시 그리기: `fix_frames_job.json`의 units에 [편, 장면, 첫 장, 끝 장, 간격]을 적고 `fix_frames.yml`로 돌린다.
원래 런의 조각(3일 보관) 위에 새 장만 덮고 합친다. 182장에 그리기 20분, 합치기 15분.
