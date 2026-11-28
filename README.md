# DCU OSS AI Quiz

OSS, Git, Python 주제로 AI 객관식 퀴즈를 풀 수 있는 Streamlit 앱입니다. 3문제 또는 5문제를 선택할 수 있고, 퀴즈가 끝나면 점수와 문제별 풀이 기록을 확인하고 CSV로 내려받을 수 있습니다. 틀린 문제는 오답노트에서 다시 풀 수 있습니다.

## 실행

1. 가상 환경을 만들고 패키지를 설치합니다.

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. 로컬의 `.streamlit/secrets.toml`에 본인의 Gemini API 키를 설정합니다. 이 파일은 Git에 올라가지 않도록 제외되어 있습니다.

   ```toml
   GEMINI_API_KEY = "본인의_API_키"
   ```

3. 앱을 실행합니다.

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run 04_oss_quiz.py
   ```

퀴즈 기록과 오답노트는 브라우저 세션에 저장됩니다. 새 퀴즈를 시작하면 점수와 통계 기록은 초기화되고, 오답노트는 현재 세션에 남습니다.
