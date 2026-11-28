import csv
import io
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import streamlit as st
from streamlit.testing.v1 import AppTest

from quiz_statistics import calculate_statistics, convert_history_to_csv


ROOT = Path(__file__).resolve().parents[1]
QUESTION = json.dumps({
    "question": "테스트 문제",
    "options": ["정답", "오답1", "오답2", "오답3"],
    "correct_index": 0,
    "hint": "힌트",
    "explanation": "해설",
}, ensure_ascii=False)


def button(app, label):
    return next(item for item in app.button if item.label == label)


class QuizFlowTest(unittest.TestCase):
    def test_three_and_five_question_sessions(self):
        for count in (3, 5):
            with self.subTest(question_count=count):
                st.cache_resource.clear()
                models = SimpleNamespace(
                    generate_content=Mock(return_value=SimpleNamespace(text=QUESTION))
                )
                with patch.object(st, "secrets", {"GEMINI_API_KEY": "test"}), patch(
                    "google.genai.Client", return_value=SimpleNamespace(models=models)
                ):
                    app = AppTest.from_file(str(ROOT / "04_oss_quiz.py"), default_timeout=20).run()
                    self.assertFalse(app.exception)
                    app.selectbox[2].set_value(count).run()
                    button(app, "새 문제 생성").click().run()

                    for number in range(1, count + 1):
                        app.radio[0].set_value(1 if number == 2 else 0).run()
                        button(app, "정답 확인").click().run()
                        app.run()
                        self.assertFalse(app.exception)
                        self.assertEqual(app.session_state.score, number - (number >= 2))
                        self.assertEqual(len(app.session_state.quiz_history), number)
                        self.assertEqual(len(app.session_state.wrong_notes), number >= 2)
                        self.assertTrue(app.radio[0].disabled)
                        if number < count:
                            button(app, "다음 문제").click().run()
                            self.assertEqual(app.session_state.current_question, number + 1)

                    stats = calculate_statistics(count, app.session_state.score)
                    csv_data = convert_history_to_csv(app.session_state.quiz_history, stats)
                    self.assertTrue(csv_data.startswith(b"\xef\xbb\xbf"))
                    rows = list(csv.reader(io.StringIO(csv_data.decode("utf-8-sig"))))
                    header_index = next(i for i, row in enumerate(rows) if row and row[0] == "번호")
                    self.assertEqual(len(rows[header_index + 1:]), count)
                    self.assertEqual(models.generate_content.call_count, count)

                    button(app, "다시 시작").click().run()
                    self.assertIsNone(app.session_state.quiz)
                    self.assertEqual(app.session_state.score, 0)
                    self.assertEqual(app.session_state.quiz_history, [])
                    self.assertEqual(len(app.session_state.wrong_notes), 1)
                    self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
