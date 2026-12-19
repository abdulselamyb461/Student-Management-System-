
from database import (
    add_student,
    get_students,
    search_students,
    update_student,
    delete_student,
    count_students,
    count_departments,
    add_course_result,
    get_course_results,
    update_course_result,
    delete_course_result,
    count_courses,
    get_average_score
)


def create_student(student):
    add_student(student)


def get_all_students():
    return get_students()


def find_students(keyword):
    return search_students(keyword)


def edit_student(student_id, student):
    update_student(student_id, student)


def remove_student(student_id):
    delete_student(student_id)


def get_total_students():
    return count_students()


def get_total_departments():
    return count_departments()


# Academic results functions
def create_course_result(result):
    add_course_result(result)


def get_all_course_results(student_id=None):
    return get_course_results(student_id)


def edit_course_result(result_id, result):
    update_course_result(result_id, result)


def remove_course_result(result_id):
    delete_course_result(result_id)


def get_total_courses():
    return count_courses()


def get_average_student_score():
    return get_average_score()
