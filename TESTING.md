# **Student Data**

# Testing

The testing approach is as follows:

1. Manual testing of user stories
2. Automated unit testing using pytest

## **Manuel testing**

I performed manual tests in this project as follows:

# *User stories testing

### **__Inputs:__**

In this project's input sections, I've conducted thorough testing to anticipate errors that might result
from user input. I've focused on scenarios prone to errors, such as entering a number instead of 
a required string and managing special characters. I've implemented extensive input validation across 
all user inputs to guarantee robust error handling.

The user is required to enter only the desired numbers and letters that are in the menu. If it does not enter, 
the following error message is displayed:

![Inputs](docs/screenshots/manuel.test.1.png)

## **Automated testing (pytest)**

The `tests/` folder contains 64 automated tests written with pytest. They cover:

- **Average and Pass/Fail:** averages above and below the pass mark, the boundary case of exactly 40,
  and the lowest and highest possible scores.
- **Invalid input:** bad names and surnames, lesson numbers that are out of range or not numbers,
  scores that are not whole numbers, and scores outside 0–100. Each test checks that the program
  shows an error message and asks again instead of crashing.
- **Saving and listing data, and the main menu.**

The tests do not connect to Google Sheets and do not need `creds.json`. The Google libraries are
replaced with mock objects in `tests/conftest.py`, and the user's typing is simulated, so the tests
run offline in under a second.

How to run the tests:

```
pip install -r requirements.txt
python3 -m pytest -v
```

Result: all 64 tests pass.

## Browser Compatibility

- Google Chrome
- Microsoft Edge
- Safari
- Mozilla Firefox

Appearance and functionality appear to be consistent throughout all browsers.

## **__Bugs and fixes:_**

1. In the user_parameter function:
Fixed an indentation issue with the else block inside the while loop for validating lesson numbers.

The automated tests then found the following bugs, which are now fixed:

- **Crash on a non-number lesson:** if the first lesson answer was not a number (for example "abc"),
  the program crashed with an `UnboundLocalError` because `selected_index` had not been set yet.
  The lesson input is now only accepted when it is a number from 1 to 4; anything else shows
  an error message and asks again.
- **Average of exactly 40 failed:** the pass mark is 40, but the code used `> 40`, so an average of
  exactly 40 was marked as failing. It now uses `>= 40` (in the new `calculate_status()` function).
- **No score limit:** scores such as 500 were accepted. Scores must now be whole numbers from 0 to 100.
- **Inconsistent wording:** the status was "Passed" or "Fail". It is now "Pass" or "Fail".

2. As a result of PEP8 verification, the following issues were detected:

# **_PEP8 Python Linter:_**

Below are screenshots of the result I received from the Python linter for the `run.py` file:

![run.py](docs/screenshots/errors.pep8.png)

After resolving all problems in the `run.py` file, no more errors were produced.

![PEP8 No Errors](docs/screenshots/noerrors.pep8.png)

How did I fix it?

- I removed all the white spaces and blank lines.
- I encountered an error because the lines were too long. I arranged the lines according to the desired length.
 And I checked the indentations.












