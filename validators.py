# validators.py

import re


def validate_country_code(code):
    """
    Validates country code.
    Rule: Must start with '+' followed by exactly 2 digits.
    Example: +91
    """
    if re.search(r'^\+\d{2}$', code):
        return True
    return False


def validate_mobile(mobile_number):
    """
    Validates the mobile number.
    Rule: 10 digit mobile number should be entered.
    """
    if not mobile_number:
        return False

    if len(mobile_number) == 10 and mobile_number.isdigit():
        return True
    return False


def validate_password(password):
    """
    Validates password complexity.

    Rules:
    - Maximum 30 characters.
    - Minimum one upper case.
    - Minimum one lower case.
    - Minimum one special character.
    """
    if not password:
        return False

    if len(password) > 30:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False

    return True


def validate_user_id(user_id):
    """
    Validates the User ID.
    Rule: Text value minimum 5 and maximum 20 characters.
    """
    if not user_id:
        return False

    length = len(user_id)
    if 5 <= length <= 20:
        return True
    return False


def validate_name(name):
    """
    Validates the Customer Name.
    Rule: Text value for Customer name (Maximum 50 characters).
    """
    if not name:
        return False

    if len(name) <= 50:
        return True
    return False


def validate_email(email):
    """
    Validates the Email field.
    Since specific format isn't defined, we apply standard email regex.
    """
    if not email:
        return False

    # Standard email regex pattern
    pattern = r"^[a-zA-Z0-9]+@[a-zA-Z]+\.[a-zA-Z]{2,3}$"

    if re.match(pattern, email):
        return True
    return False
