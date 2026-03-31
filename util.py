import secrets
import string
import random
from datetime import date


def generate_id(length=11):
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for i in range(length))


def generate_date():
    return date.today().strftime("%Y-%m-%d")

# def generate_random_date():
#     return date.today().strftime("%Y-%m-%d") + "-" + str(random.randint(1, 365))

def generate_random_date():
    random_day = random.randint(1, 30)
    # random_date = date(2025, 11, random_day).isoformat()
    random_date = date(2026, 1, 1).isoformat()
    return random_date


def generate_mussori_id(index, prefix="dwmmus", total_length=11):
    remaining_length = total_length - len(prefix)
    number_part = str(index).zfill(remaining_length)
    return prefix + number_part

def generate_mussori_id(index, prefix="raptos", total_length=11):
    remaining_length = total_length - len(prefix)
    number_part = str(index).zfill(remaining_length)
    return prefix + number_part

# def generate_nacala_id(index, prefix="makala", total_length=11):
def generate_nacala_id(index, prefix="lilpo", total_length=11):
    remaining_length = total_length - len(prefix)
    number_part = str(index).zfill(remaining_length)
    return prefix + number_part