"""
Tests for run.py.

None of these tests touch Google Sheets: conftest.py replaces the Google
libraries with fakes, and the `answers` fixture types the user's input.
"""
from unittest.mock import MagicMock

import pytest

import run
from conftest import OutOfAnswers

VALID_NAME = "Anna"
VALID_SURNAME = "Smith"
ENGLISH = "1"


def add_student(answers, score_one, score_two):
    """Run user_parameter() with valid details and the given two scores."""
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, str(score_one), str(score_two))
    return run.user_parameter()


# ---------------------------------------------------------------------------
# Offline check
# ---------------------------------------------------------------------------

def test_tests_do_not_use_real_google_connection():
    assert isinstance(run.GSPREAD_CLIENT, MagicMock)
    assert isinstance(run.CREDS, MagicMock)


# ---------------------------------------------------------------------------
# Average and Pass/Fail
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score_one, score_two, expected_status",
    [
        (80, 60, "Pass"),    # average 70
        (100, 100, "Pass"),  # average 100, highest
        (0, 100, "Pass"),    # average 50, very different scores
        (41, 40, "Pass"),    # average 40.5, just above the pass mark
        (39, 40, "Fail"),    # average 39.5, just below the pass mark
        (20, 30, "Fail"),    # average 25
        (0, 0, "Fail"),      # average 0, lowest
    ],
)
def test_status_from_average(answers, score_one, score_two, expected_status):
    student = add_student(answers, score_one, score_two)
    assert student.status == expected_status


@pytest.mark.parametrize(
    "score_one, score_two",
    [
        (40, 40),  # both scores exactly 40
        (30, 50),  # different scores, average exactly 40
    ],
)
def test_average_of_exactly_40_passes(answers, score_one, score_two):
    """Boundary case: 40 is the pass mark, so exactly 40 passes."""
    student = add_student(answers, score_one, score_two)
    assert student.status == "Pass"


@pytest.mark.parametrize(
    "score_one, score_two, expected_average",
    [(80, 60, 70), (41, 40, 40.5), (0, 0, 0), (100, 100, 100)],
)
def test_calculate_average(score_one, score_two, expected_average):
    assert run.calculate_average(score_one, score_two) == expected_average


@pytest.mark.parametrize(
    "score_one, score_two, expected_status",
    [(40, 40, "Pass"), (30, 50, "Pass"), (39, 40, "Fail"), (90, 0, "Pass")],
)
def test_calculate_status(score_one, score_two, expected_status):
    assert run.calculate_status(score_one, score_two) == expected_status


def test_status_only_uses_pass_or_fail():
    statuses = {
        run.calculate_status(one, two)
        for one in range(0, 101, 10)
        for two in range(0, 101, 10)
    }
    assert statuses == {"Pass", "Fail"}


def test_student_record_holds_the_entered_details(answers):
    answers("Anna", "Smith", "3", "70", "55")
    student = run.user_parameter()

    assert student.name == "Anna"
    assert student.surname == "Smith"
    assert student.lesson == "Math"
    assert student.score_one == 70
    assert student.score_two == 55


@pytest.mark.parametrize(
    "choice, lesson",
    [("1", "English"), ("2", "Science"), ("3", "Math"), ("4", "History")],
)
def test_each_lesson_number_maps_to_its_lesson(answers, choice, lesson):
    answers(VALID_NAME, VALID_SURNAME, choice, "50", "50")
    assert run.user_parameter().lesson == lesson


# ---------------------------------------------------------------------------
# Invalid input: the program should reject it and ask again
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_name", ["", "A", "Anna1", "Anna Maria", "123"])
def test_invalid_name_is_rejected_then_asked_again(answers, capsys, bad_name):
    prompts = answers(bad_name, "Anna", VALID_SURNAME, ENGLISH, "50", "50")
    student = run.user_parameter()

    assert student.name == "Anna"
    assert prompts[:2] == ["Enter Student Name: ", "Enter Student Name: "]
    assert "is invalid" in capsys.readouterr().out


@pytest.mark.parametrize("bad_surname", ["", "S", "Smith!", "O'Neil"])
def test_invalid_surname_is_rejected_then_asked_again(
        answers, capsys, bad_surname):
    answers(VALID_NAME, bad_surname, "Smith", ENGLISH, "50", "50")
    student = run.user_parameter()

    assert student.surname == "Smith"
    assert "is invalid" in capsys.readouterr().out


@pytest.mark.parametrize("bad_lesson", ["0", "5", "99"])
def test_out_of_range_lesson_number_is_rejected(answers, capsys, bad_lesson):
    answers(VALID_NAME, VALID_SURNAME, bad_lesson, "2", "50", "50")
    student = run.user_parameter()

    assert student.lesson == "Science"
    assert "Invalid lesson number" in capsys.readouterr().out


@pytest.mark.parametrize("bad_lesson", ["abc", "", "-1", "1.5"])
def test_non_number_lesson_is_rejected(answers, capsys, bad_lesson):
    """Used to crash with UnboundLocalError; now it asks again."""
    answers(VALID_NAME, VALID_SURNAME, bad_lesson, "2", "50", "50")
    student = run.user_parameter()

    assert student.lesson == "Science"
    assert "Invalid lesson number" in capsys.readouterr().out


def test_several_bad_lesson_answers_in_a_row(answers, capsys):
    prompts = answers(
        VALID_NAME, VALID_SURNAME, "abc", "9", "", "4", "50", "50")
    student = run.user_parameter()

    assert student.lesson == "History"
    lesson_prompts = [p for p in prompts if p.startswith("Enter a lesson")]
    assert len(lesson_prompts) == 4
    assert capsys.readouterr().out.count("Invalid lesson number") == 3


@pytest.mark.parametrize("bad_score", ["", "abc", "-5", "45.5", "fifty"])
def test_invalid_first_score_is_rejected(answers, capsys, bad_score):
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, bad_score, "60", "50")
    student = run.user_parameter()

    assert student.score_one == 60
    assert "Please use only numbers" in capsys.readouterr().out


@pytest.mark.parametrize("bad_score", ["", "abc", "-5", "45.5"])
def test_invalid_second_score_is_rejected(answers, capsys, bad_score):
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, "60", bad_score, "50")
    student = run.user_parameter()

    assert student.score_two == 50
    assert "Please use only numbers" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Score range: 0 to 100
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("too_high", ["101", "150", "1000"])
def test_first_score_above_100_is_rejected(answers, capsys, too_high):
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, too_high, "60", "50")
    student = run.user_parameter()

    assert student.score_one == 60
    assert "between 0 and 100" in capsys.readouterr().out


@pytest.mark.parametrize("too_high", ["101", "999"])
def test_second_score_above_100_is_rejected(answers, capsys, too_high):
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, "60", too_high, "50")
    student = run.user_parameter()

    assert student.score_two == 50
    assert "between 0 and 100" in capsys.readouterr().out


@pytest.mark.parametrize("edge_score", ["0", "100"])
def test_scores_of_0_and_100_are_accepted(answers, capsys, edge_score):
    answers(VALID_NAME, VALID_SURNAME, ENGLISH, edge_score, edge_score)
    student = run.user_parameter()

    assert student.score_one == int(edge_score)
    assert student.score_two == int(edge_score)
    assert "invalid" not in capsys.readouterr().out


def test_get_exam_score_keeps_asking_until_valid(answers, capsys):
    prompts = answers("-1", "101", "abc", "75")

    assert run.get_exam_score("Score:") == 75
    assert len(prompts) == 4
    output = capsys.readouterr().out
    assert output.count("Please use only numbers") == 2
    assert output.count("between 0 and 100") == 1


# ---------------------------------------------------------------------------
# Saving and listing (uses the fake spreadsheet)
# ---------------------------------------------------------------------------

def test_save_to_sheet_appends_one_row(sheet):
    student = run.StudentData("Anna", "Smith", "Math", 70, 55, "Pass")
    run.save_to_sheet(student)

    sheet.worksheet.assert_called_once_with("studentData")
    sheet.worksheet.return_value.append_row.assert_called_once_with(
        ["Anna", "Smith", "Math", 70, 55, "Pass"])


def test_list_prints_every_row(sheet, capsys):
    sheet.worksheet.return_value.get_all_values.return_value = [
        ["Anna", "Smith", "Math", "70", "55", "Pass"],
        ["Ben", "Jones", "History", "20", "30", "Fail"],
    ]
    run.student_data_gspread_list()
    output = capsys.readouterr().out

    assert "Student Name: Anna" in output
    assert "Student Name: Ben" in output
    assert "Student Lesson Status: Fail" in output


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

def test_menu_exit(answers, capsys):
    answers("3")
    run.main()
    assert "Exiting program." in capsys.readouterr().out


def test_menu_rejects_invalid_choice(answers, capsys):
    answers("7", "3")
    run.main()
    assert "Invalid choice" in capsys.readouterr().out


def test_menu_add_student_saves_to_sheet(answers, sheet):
    answers("1", "Anna", "Smith", "1", "80", "60", "3")
    run.main()

    sheet.worksheet.return_value.append_row.assert_called_once_with(
        ["Anna", "Smith", "English", 80, 60, "Pass"])


def test_out_of_answers_helper_stops_endless_loops(answers):
    answers()
    with pytest.raises(OutOfAnswers):
        run.main()
