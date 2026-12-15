export interface paths {
    "/auth/login": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Login */
        post: operations["login_auth_login_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/me": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Me */
        get: operations["me_auth_me_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/users": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Users */
        get: operations["list_users_auth_users_get"];
        put?: never;
        /** Create User */
        post: operations["create_user_auth_users_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/users/{user_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get User */
        get: operations["get_user_auth_users__user_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /** Update User */
        patch: operations["update_user_auth_users__user_id__patch"];
        trace?: never;
    };
    "/auth/users/{user_id}/password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /** Reset User Password */
        put: operations["reset_user_password_auth_users__user_id__password_put"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/logout": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Logout */
        post: operations["logout_auth_logout_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/change-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Change Password */
        post: operations["change_password_auth_change_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/forgot-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Forgot Password */
        post: operations["forgot_password_auth_forgot_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/reset-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Complete Recovery */
        post: operations["complete_recovery_auth_reset_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/password-recovery-requests": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Recovery Requests */
        get: operations["list_recovery_requests_auth_password_recovery_requests_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/password-recovery-requests/{request_id}/approve": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Approve Recovery */
        post: operations["approve_recovery_auth_password_recovery_requests__request_id__approve_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/password-recovery-requests/{request_id}/reject": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Reject Recovery */
        post: operations["reject_recovery_auth_password_recovery_requests__request_id__reject_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/auth/password-recovery-requests/{request_id}/mark-sent": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Mark Recovery Sent */
        post: operations["mark_recovery_sent_auth_password_recovery_requests__request_id__mark_sent_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/curriculums": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Curriculums */
        get: operations["list_curriculums_curriculums_get"];
        put?: never;
        /** Create Curriculum */
        post: operations["create_curriculum_curriculums_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/curriculums/{curriculum_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Curriculum */
        get: operations["get_curriculum_curriculums__curriculum_id__get"];
        put?: never;
        post?: never;
        /** Delete Curriculum */
        delete: operations["delete_curriculum_curriculums__curriculum_id__delete"];
        options?: never;
        head?: never;
        /** Update Curriculum */
        patch: operations["update_curriculum_curriculums__curriculum_id__patch"];
        trace?: never;
    };
    "/curriculums/{curriculum_id}/courses": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Curriculum Courses */
        get: operations["list_curriculum_courses_curriculums__curriculum_id__courses_get"];
        put?: never;
        /** Add Curriculum Course */
        post: operations["add_curriculum_course_curriculums__curriculum_id__courses_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/curriculums/{curriculum_id}/courses/{course_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /** Update Curriculum Course */
        put: operations["update_curriculum_course_curriculums__curriculum_id__courses__course_id__put"];
        post?: never;
        /** Remove Curriculum Course */
        delete: operations["remove_curriculum_course_curriculums__curriculum_id__courses__course_id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/academic-years": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Academic Years */
        get: operations["list_academic_years_academic_years_get"];
        put?: never;
        /** Create Academic Year */
        post: operations["create_academic_year_academic_years_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/academic-years/{year_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Academic Year */
        get: operations["get_academic_year_academic_years__year_id__get"];
        put?: never;
        post?: never;
        /** Delete Academic Year */
        delete: operations["delete_academic_year_academic_years__year_id__delete"];
        options?: never;
        head?: never;
        /** Update Academic Year */
        patch: operations["update_academic_year_academic_years__year_id__patch"];
        trace?: never;
    };
    "/semesters": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Semesters */
        get: operations["list_semesters_semesters_get"];
        put?: never;
        /** Create Semester */
        post: operations["create_semester_semesters_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/semesters/{semester_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Semester */
        get: operations["get_semester_semesters__semester_id__get"];
        put?: never;
        post?: never;
        /** Delete Semester */
        delete: operations["delete_semester_semesters__semester_id__delete"];
        options?: never;
        head?: never;
        /** Update Semester */
        patch: operations["update_semester_semesters__semester_id__patch"];
        trace?: never;
    };
    "/courses": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Courses */
        get: operations["list_courses_courses_get"];
        put?: never;
        /** Create Course */
        post: operations["create_course_courses_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/courses/{course_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Course */
        get: operations["get_course_courses__course_id__get"];
        put?: never;
        post?: never;
        /** Delete Course */
        delete: operations["delete_course_courses__course_id__delete"];
        options?: never;
        head?: never;
        /** Update Course */
        patch: operations["update_course_courses__course_id__patch"];
        trace?: never;
    };
    "/courses/{course_id}/prerequisites": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Course Prerequisites */
        get: operations["list_course_prerequisites_courses__course_id__prerequisites_get"];
        put?: never;
        /** Add Course Prerequisite */
        post: operations["add_course_prerequisite_courses__course_id__prerequisites_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/courses/{course_id}/prerequisites/{prerequisite_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /** Remove Course Prerequisite */
        delete: operations["remove_course_prerequisite_courses__course_id__prerequisites__prerequisite_id__delete"];
        options?: never;
        head?: never;
        /** Update Course Prerequisite */
        patch: operations["update_course_prerequisite_courses__course_id__prerequisites__prerequisite_id__patch"];
        trace?: never;
    };
    "/students": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Students */
        get: operations["list_students_students_get"];
        put?: never;
        /** Create Student */
        post: operations["create_student_students_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/students/{user_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Student */
        get: operations["get_student_students__user_id__get"];
        put?: never;
        post?: never;
        /** Delete Student */
        delete: operations["delete_student_students__user_id__delete"];
        options?: never;
        head?: never;
        /** Update Student */
        patch: operations["update_student_students__user_id__patch"];
        trace?: never;
    };
    "/lecturers": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Lecturers */
        get: operations["list_lecturers_lecturers_get"];
        put?: never;
        /** Create Lecturer */
        post: operations["create_lecturer_lecturers_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/lecturers/{user_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Lecturer */
        get: operations["get_lecturer_lecturers__user_id__get"];
        put?: never;
        post?: never;
        /** Delete Lecturer */
        delete: operations["delete_lecturer_lecturers__user_id__delete"];
        options?: never;
        head?: never;
        /** Update Lecturer */
        patch: operations["update_lecturer_lecturers__user_id__patch"];
        trace?: never;
    };
    "/rooms": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Room */
        get: operations["list_room_rooms_get"];
        put?: never;
        /** Create Room */
        post: operations["create_room_rooms_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/rooms/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Room */
        get: operations["get_room_rooms__id__get"];
        put?: never;
        post?: never;
        /** Delete Room */
        delete: operations["delete_room_rooms__id__delete"];
        options?: never;
        head?: never;
        /** Update Room */
        patch: operations["update_room_rooms__id__patch"];
        trace?: never;
    };
    "/course-classes": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Course Class */
        get: operations["list_course_class_course_classes_get"];
        put?: never;
        /** Create Course Class */
        post: operations["create_course_class_course_classes_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/course-classes/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Course Class */
        get: operations["get_course_class_course_classes__id__get"];
        put?: never;
        post?: never;
        /** Delete Course Class */
        delete: operations["delete_course_class_course_classes__id__delete"];
        options?: never;
        head?: never;
        /** Update Course Class */
        patch: operations["update_course_class_course_classes__id__patch"];
        trace?: never;
    };
    "/teaching-assignments": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Teaching Assignment */
        get: operations["list_teaching_assignment_teaching_assignments_get"];
        put?: never;
        /** Create Teaching Assignment */
        post: operations["create_teaching_assignment_teaching_assignments_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/teaching-assignments/{course_class_id}/{lecturer_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Teaching Assignment */
        get: operations["get_teaching_assignment_teaching_assignments__course_class_id___lecturer_id__get"];
        put?: never;
        post?: never;
        /** Delete Teaching Assignment */
        delete: operations["delete_teaching_assignment_teaching_assignments__course_class_id___lecturer_id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/lesson-periods": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Lesson Period */
        get: operations["list_lesson_period_lesson_periods_get"];
        put?: never;
        /** Create Lesson Period */
        post: operations["create_lesson_period_lesson_periods_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/lesson-periods/{period_no}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Lesson Period */
        get: operations["get_lesson_period_lesson_periods__period_no__get"];
        put?: never;
        post?: never;
        /** Delete Lesson Period */
        delete: operations["delete_lesson_period_lesson_periods__period_no__delete"];
        options?: never;
        head?: never;
        /** Update Lesson Period */
        patch: operations["update_lesson_period_lesson_periods__period_no__patch"];
        trace?: never;
    };
    "/class-schedules": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Class Schedule */
        get: operations["list_class_schedule_class_schedules_get"];
        put?: never;
        /** Create Class Schedule */
        post: operations["create_class_schedule_class_schedules_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/class-schedules/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Class Schedule */
        get: operations["get_class_schedule_class_schedules__id__get"];
        put?: never;
        post?: never;
        /** Delete Class Schedule */
        delete: operations["delete_class_schedule_class_schedules__id__delete"];
        options?: never;
        head?: never;
        /** Update Class Schedule */
        patch: operations["update_class_schedule_class_schedules__id__patch"];
        trace?: never;
    };
    "/class-sessions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Class Session */
        get: operations["list_class_session_class_sessions_get"];
        put?: never;
        /** Create Class Session */
        post: operations["create_class_session_class_sessions_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/class-sessions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Class Session */
        get: operations["get_class_session_class_sessions__id__get"];
        put?: never;
        post?: never;
        /** Delete Class Session */
        delete: operations["delete_class_session_class_sessions__id__delete"];
        options?: never;
        head?: never;
        /** Update Class Session */
        patch: operations["update_class_session_class_sessions__id__patch"];
        trace?: never;
    };
    "/exam-schedules": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Exam Schedule */
        get: operations["list_exam_schedule_exam_schedules_get"];
        put?: never;
        /** Create Exam Schedule */
        post: operations["create_exam_schedule_exam_schedules_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/exam-schedules/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Exam Schedule */
        get: operations["get_exam_schedule_exam_schedules__id__get"];
        put?: never;
        post?: never;
        /** Delete Exam Schedule */
        delete: operations["delete_exam_schedule_exam_schedules__id__delete"];
        options?: never;
        head?: never;
        /** Update Exam Schedule */
        patch: operations["update_exam_schedule_exam_schedules__id__patch"];
        trace?: never;
    };
    "/registration-periods": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Registration Period */
        get: operations["list_registration_period_registration_periods_get"];
        put?: never;
        /** Create Registration Period */
        post: operations["create_registration_period_registration_periods_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/registration-periods/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Registration Period */
        get: operations["get_registration_period_registration_periods__id__get"];
        put?: never;
        post?: never;
        /** Delete Registration Period */
        delete: operations["delete_registration_period_registration_periods__id__delete"];
        options?: never;
        head?: never;
        /** Update Registration Period */
        patch: operations["update_registration_period_registration_periods__id__patch"];
        trace?: never;
    };
    "/registration-periods/{id}/open": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Open Registration Period */
        post: operations["open_registration_period_registration_periods__id__open_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/registration-periods/{id}/close": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Close Registration Period */
        post: operations["close_registration_period_registration_periods__id__close_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/enrollments": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Enrollment */
        get: operations["list_enrollment_enrollments_get"];
        put?: never;
        /** Create Enrollment */
        post: operations["create_enrollment_enrollments_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/enrollments/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Enrollment */
        get: operations["get_enrollment_enrollments__id__get"];
        put?: never;
        post?: never;
        /** Delete Enrollment */
        delete: operations["delete_enrollment_enrollments__id__delete"];
        options?: never;
        head?: never;
        /** Update Enrollment */
        patch: operations["update_enrollment_enrollments__id__patch"];
        trace?: never;
    };
    "/my/enrollments": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List My Enrollments */
        get: operations["list_my_enrollments_my_enrollments_get"];
        put?: never;
        /** Register Course Class */
        post: operations["register_course_class_my_enrollments_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/enrollments/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Enrollment Detail */
        get: operations["enrollment_detail_my_enrollments__id__get"];
        put?: never;
        post?: never;
        /** Cancel Course Registration */
        delete: operations["cancel_course_registration_my_enrollments__id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/attendance": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Attendance */
        get: operations["list_attendance_attendance_get"];
        put?: never;
        /** Create Attendance */
        post: operations["create_attendance_attendance_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/attendance/{class_session_id}/{enrollment_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Attendance */
        get: operations["get_attendance_attendance__class_session_id___enrollment_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /** Update Attendance */
        patch: operations["update_attendance_attendance__class_session_id___enrollment_id__patch"];
        trace?: never;
    };
    "/grade-components": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Grade Component */
        get: operations["list_grade_component_grade_components_get"];
        put?: never;
        /** Create Grade Component */
        post: operations["create_grade_component_grade_components_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/grade-components/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Grade Component */
        get: operations["get_grade_component_grade_components__id__get"];
        put?: never;
        post?: never;
        /** Delete Grade Component */
        delete: operations["delete_grade_component_grade_components__id__delete"];
        options?: never;
        head?: never;
        /** Update Grade Component */
        patch: operations["update_grade_component_grade_components__id__patch"];
        trace?: never;
    };
    "/grades/classes/{course_class_id}/finalize": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Finalize Grades */
        post: operations["finalize_grades_grades_classes__course_class_id__finalize_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/grades": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Grade */
        get: operations["list_grade_grades_get"];
        put?: never;
        /** Create Grade */
        post: operations["create_grade_grades_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/grades/{enrollment_id}/{grade_component_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Grade */
        get: operations["get_grade_grades__enrollment_id___grade_component_id__get"];
        put?: never;
        post?: never;
        /** Delete Grade */
        delete: operations["delete_grade_grades__enrollment_id___grade_component_id__delete"];
        options?: never;
        head?: never;
        /** Update Grade */
        patch: operations["update_grade_grades__enrollment_id___grade_component_id__patch"];
        trace?: never;
    };
    "/grades/classes/{course_class_id}/import-template": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Grade Import Template */
        get: operations["grade_import_template_grades_classes__course_class_id__import_template_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/grades/classes/{course_class_id}/import/preview": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Grade Import Preview */
        post: operations["grade_import_preview_grades_classes__course_class_id__import_preview_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/grades/classes/{course_class_id}/import/confirm": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Grade Import Confirm */
        post: operations["grade_import_confirm_grades_classes__course_class_id__import_confirm_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Create Notification */
        post: operations["create_notification_notifications_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications/inbox": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Inbox */
        get: operations["list_inbox_notifications_inbox_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications/unread-count": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Notification Unread Count */
        get: operations["notification_unread_count_notifications_unread_count_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications/sent": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List Sent */
        get: operations["list_sent_notifications_sent_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications/{notification_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Notification Detail */
        get: operations["notification_detail_notifications__notification_id__get"];
        put?: never;
        post?: never;
        /** Archive Notification */
        delete: operations["archive_notification_notifications__notification_id__delete"];
        options?: never;
        head?: never;
        /** Update Notification */
        patch: operations["update_notification_notifications__notification_id__patch"];
        trace?: never;
    };
    "/notifications/{notification_id}/publish": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Publish Notification */
        post: operations["publish_notification_notifications__notification_id__publish_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/notifications/{notification_id}/read": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Mark Notification Read */
        post: operations["mark_notification_read_notifications__notification_id__read_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/enrollments/summary": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Enrollment Summary */
        get: operations["enrollment_summary_my_enrollments_summary_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/results": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Results */
        get: operations["my_results_my_results_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/results/{course_class_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Result */
        get: operations["my_result_my_results__course_class_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/academic-summary": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Academic Summary */
        get: operations["my_academic_summary_my_academic_summary_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/learning-progress": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Learning Progress */
        get: operations["my_learning_progress_my_learning_progress_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/learning-progress/courses": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Progress Courses */
        get: operations["my_progress_courses_my_learning_progress_courses_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/learning-progress/curriculum": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Progress Curriculum */
        get: operations["my_progress_curriculum_my_learning_progress_curriculum_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/schedules/classes": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Class Schedule */
        get: operations["my_class_schedule_my_schedules_classes_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/schedules/exams": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Exam Schedule */
        get: operations["my_exam_schedule_my_schedules_exams_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/my/schedules/teaching": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** My Teaching Schedule */
        get: operations["my_teaching_schedule_my_schedules_teaching_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/course-classes/{course_class_id}/students": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Class Roster */
        get: operations["get_class_roster_course_classes__course_class_id__students_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/course-classes/{course_class_id}/students/export": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Export Class Roster */
        get: operations["export_class_roster_course_classes__course_class_id__students_export_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        /** AcademicSummary */
        AcademicSummary: {
            /** Published Courses */
            published_courses: number;
            /** Earned Credits */
            earned_credits: number;
            /** Gpa 4 */
            gpa_4: string | null;
        };
        /** AcademicYearListResponse */
        AcademicYearListResponse: {
            /** Items */
            items: components["schemas"]["AcademicYearResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** AcademicYearResponse */
        AcademicYearResponse: {
            /** Id */
            id: string;
            /** Code */
            code: string;
            /** Start Year */
            start_year: number;
            /** End Year */
            end_year: number;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
            status: components["schemas"]["AcademicYearStatus"];
        };
        /**
         * AcademicYearStatus
         * @enum {string}
         */
        AcademicYearStatus: "PLANNED" | "ACTIVE" | "CLOSED";
        /** AddCoursePrerequisiteBody */
        AddCoursePrerequisiteBody: {
            /**
             * Prerequisite Course Id
             * Format: uuid
             */
            prerequisite_course_id: string;
            /** Minimum Grade */
            minimum_grade: string;
        };
        /** AddCurriculumCourseBody */
        AddCurriculumCourseBody: {
            /**
             * Course Id
             * Format: uuid
             */
            course_id: string;
            /** Recommended Semester */
            recommended_semester: number;
            /** Is Required */
            is_required: boolean;
            /**
             * Course Group
             * @default
             */
            course_group: string;
        };
        /** AttendanceListResponse */
        AttendanceListResponse: {
            /** Items */
            items: components["schemas"]["AttendanceResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** AttendanceResponse */
        AttendanceResponse: {
            /** Class Session Id */
            class_session_id: string;
            /** Enrollment Id */
            enrollment_id: string;
            status: components["schemas"]["AttendanceStatus"];
            /** Note */
            note: string;
            /** Marked By */
            marked_by: string;
            /**
             * Marked At
             * Format: date-time
             */
            marked_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * AttendanceStatus
         * @enum {string}
         */
        AttendanceStatus: "PRESENT" | "ABSENT" | "LATE" | "EXCUSED";
        /** Body_grade_import_preview_grades_classes__course_class_id__import_preview_post */
        Body_grade_import_preview_grades_classes__course_class_id__import_preview_post: {
            /**
             * File
             * Format: binary
             */
            file: string;
        };
        /** CalendarEvent */
        CalendarEvent: {
            /** Id */
            id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Class Code */
            class_code: string;
            /**
             * Date
             * Format: date
             */
            date: string;
            /** Room Id */
            room_id: string;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /** Status */
            status: string;
            /** Kind */
            kind: string;
            /** Topic */
            topic?: string | null;
            /** Exam Type */
            exam_type?: string | null;
        };
        /** ChangePasswordBody */
        ChangePasswordBody: {
            /**
             * Current Password
             * Format: password
             */
            current_password: string;
            /**
             * New Password
             * Format: password
             */
            new_password: string;
        };
        /** ClassRosterStudent */
        ClassRosterStudent: {
            /** Enrollment Id */
            enrollment_id: string;
            /** Student Id */
            student_id: string;
            /** Student Code */
            student_code: string;
            /** Full Name */
            full_name: string;
            /** Email */
            email: string;
            /** Status */
            status: string;
        };
        /** ClassScheduleListResponse */
        ClassScheduleListResponse: {
            /** Items */
            items: components["schemas"]["ClassScheduleResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** ClassScheduleResponse */
        ClassScheduleResponse: {
            /** Id */
            id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Room Id */
            room_id: string;
            /** Day Of Week */
            day_of_week: number;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
        };
        /** ClassSessionListResponse */
        ClassSessionListResponse: {
            /** Items */
            items: components["schemas"]["ClassSessionResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** ClassSessionResponse */
        ClassSessionResponse: {
            /** Id */
            id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Class Schedule Id */
            class_schedule_id: string;
            /** Lecturer Id */
            lecturer_id: string;
            /** Room Id */
            room_id: string;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /**
             * Session Date
             * Format: date
             */
            session_date: string;
            /** Topic */
            topic: string;
            status: components["schemas"]["ClassSessionStatus"];
        };
        /**
         * ClassSessionStatus
         * @enum {string}
         */
        ClassSessionStatus: "SCHEDULED" | "COMPLETED" | "CANCELLED";
        /** CompleteRecoveryBody */
        CompleteRecoveryBody: {
            /** Token */
            token: string;
            /**
             * New Password
             * Format: password
             */
            new_password: string;
        };
        /** CourseClassListResponse */
        CourseClassListResponse: {
            /** Items */
            items: components["schemas"]["CourseClassResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** CourseClassResponse */
        CourseClassResponse: {
            /** Id */
            id: string;
            /** Course Id */
            course_id: string;
            /** Semester Id */
            semester_id: string;
            /** Class Code */
            class_code: string;
            /** Capacity */
            capacity: number;
            status: components["schemas"]["CourseClassStatus"];
            grading_status: components["schemas"]["GradingStatus"];
            /** Finalized By */
            finalized_by: string | null;
            /** Finalized At */
            finalized_at: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * CourseClassStatus
         * @enum {string}
         */
        CourseClassStatus: "DRAFT" | "OPEN" | "CLOSED" | "CANCELLED";
        /** CourseListResponse */
        CourseListResponse: {
            /** Items */
            items: components["schemas"]["CourseResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** CoursePrerequisiteResponse */
        CoursePrerequisiteResponse: {
            /** Course Id */
            course_id: string;
            /** Prerequisite Course Id */
            prerequisite_course_id: string;
            /** Minimum Grade */
            minimum_grade: string;
        };
        /** CourseResponse */
        CourseResponse: {
            /** Id */
            id: string;
            /** Code */
            code: string;
            /** Name */
            name: string;
            /** Credits */
            credits: number;
            /** Description */
            description: string;
            status: components["schemas"]["CourseStatus"];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * CourseResult
         * @enum {string}
         */
        CourseResult: "PASS" | "FAIL" | "INCOMPLETE";
        /**
         * CourseStatus
         * @enum {string}
         */
        CourseStatus: "ACTIVE" | "INACTIVE";
        /** CreateAcademicYearBody */
        CreateAcademicYearBody: {
            /** Code */
            code: string;
            /** Start Year */
            start_year: number;
            /** End Year */
            end_year: number;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
        };
        /** CreateAttendanceBody */
        CreateAttendanceBody: {
            /**
             * Class Session Id
             * Format: uuid
             */
            class_session_id: string;
            /**
             * Enrollment Id
             * Format: uuid
             */
            enrollment_id: string;
            status: components["schemas"]["AttendanceStatus"];
            /**
             * Note
             * @default
             */
            note: string;
        };
        /** CreateClassScheduleBody */
        CreateClassScheduleBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Room Id
             * Format: uuid
             */
            room_id: string;
            /** Day Of Week */
            day_of_week: number;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
        };
        /** CreateClassSessionBody */
        CreateClassSessionBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Class Schedule Id
             * Format: uuid
             */
            class_schedule_id: string;
            /**
             * Lecturer Id
             * Format: uuid
             */
            lecturer_id: string;
            /**
             * Room Id
             * Format: uuid
             */
            room_id: string;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /**
             * Session Date
             * Format: date
             */
            session_date: string;
            /**
             * Topic
             * @default
             */
            topic: string;
            /** @default SCHEDULED */
            status: components["schemas"]["ClassSessionStatus"];
        };
        /** CreateCourseBody */
        CreateCourseBody: {
            /** Code */
            code: string;
            /** Name */
            name: string;
            /** Credits */
            credits: number;
            /**
             * Description
             * @default
             */
            description: string;
        };
        /** CreateCourseClassBody */
        CreateCourseClassBody: {
            /**
             * Course Id
             * Format: uuid
             */
            course_id: string;
            /**
             * Semester Id
             * Format: uuid
             */
            semester_id: string;
            /** Class Code */
            class_code: string;
            /** Capacity */
            capacity: number;
            /** @default DRAFT */
            status: components["schemas"]["CourseClassStatus"];
            /** Schedules */
            schedules?: components["schemas"]["CreateCourseClassScheduleBody"][];
        };
        /** CreateCourseClassScheduleBody */
        CreateCourseClassScheduleBody: {
            /**
             * Room Id
             * Format: uuid
             */
            room_id: string;
            /** Day Of Week */
            day_of_week: number;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
        };
        /** CreateCurriculumBody */
        CreateCurriculumBody: {
            /** Code */
            code: string;
            /** Name */
            name: string;
        };
        /** CreateEnrollmentBody */
        CreateEnrollmentBody: {
            /**
             * Student Id
             * Format: uuid
             */
            student_id: string;
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Registration Period Id
             * Format: uuid
             */
            registration_period_id: string;
        };
        /** CreateExamScheduleBody */
        CreateExamScheduleBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Room Id
             * Format: uuid
             */
            room_id: string;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            type: components["schemas"]["ExamType"];
            /**
             * Exam Date
             * Format: date
             */
            exam_date: string;
            /** @default SCHEDULED */
            status: components["schemas"]["ExamScheduleStatus"];
        };
        /** CreateGradeBody */
        CreateGradeBody: {
            /**
             * Enrollment Id
             * Format: uuid
             */
            enrollment_id: string;
            /**
             * Grade Component Id
             * Format: uuid
             */
            grade_component_id: string;
            /** Score */
            score: number | string;
        };
        /** CreateGradeComponentBody */
        CreateGradeComponentBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /** Name */
            name: string;
            /** Weight */
            weight: number | string;
            /**
             * Max Score
             * @default 10
             */
            max_score: number | string;
            /** Display Order */
            display_order: number;
        };
        /** CreateLecturerProfileBody */
        CreateLecturerProfileBody: {
            /**
             * User Id
             * Format: uuid
             */
            user_id: string;
            /** Lecturer Code */
            lecturer_code: string;
            /** Academic Title */
            academic_title: string;
            /** @default ACTIVE */
            lecturer_status: components["schemas"]["LecturerStatus"];
        };
        /** CreateLessonPeriodBody */
        CreateLessonPeriodBody: {
            /** Period No */
            period_no: number;
            /** Name */
            name: string;
            /**
             * Start Time
             * Format: time
             */
            start_time: string;
            /**
             * End Time
             * Format: time
             */
            end_time: string;
        };
        /** CreateNotificationBody */
        CreateNotificationBody: {
            type: components["schemas"]["NotificationType"];
            /** Title */
            title: string;
            /** Content */
            content: string;
            /** Course Class Id */
            course_class_id?: string | null;
        };
        /** CreateRegistrationPeriodBody */
        CreateRegistrationPeriodBody: {
            /**
             * Semester Id
             * Format: uuid
             */
            semester_id: string;
            /** Name */
            name: string;
            /**
             * Start At
             * Format: date-time
             */
            start_at: string;
            /**
             * End At
             * Format: date-time
             */
            end_at: string;
            /**
             * Cancel Until
             * Format: date-time
             */
            cancel_until: string;
            /** Max Credits */
            max_credits: number;
        };
        /** CreateRoomBody */
        CreateRoomBody: {
            /** Code */
            code: string;
            /** Building */
            building: string;
            /** Capacity */
            capacity: number;
            /** @default AVAILABLE */
            status: components["schemas"]["RoomStatus"];
        };
        /** CreateSemesterBody */
        CreateSemesterBody: {
            /**
             * Academic Year Id
             * Format: uuid
             */
            academic_year_id: string;
            /** Semester No */
            semester_no: number;
            /** Name */
            name: string;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
        };
        /** CreateStudentProfileBody */
        CreateStudentProfileBody: {
            /**
             * User Id
             * Format: uuid
             */
            user_id: string;
            /**
             * Curriculum Id
             * Format: uuid
             */
            curriculum_id: string;
            /** Student Code */
            student_code: string;
            /**
             * Enrollment Date
             * Format: date
             */
            enrollment_date: string;
            /** @default ACTIVE */
            student_status: components["schemas"]["StudentStatus"];
        };
        /** CreateTeachingAssignmentBody */
        CreateTeachingAssignmentBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Lecturer Id
             * Format: uuid
             */
            lecturer_id: string;
        };
        /** CreateUserBody */
        CreateUserBody: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /**
             * Password
             * Format: password
             */
            password: string;
            /** Full Name */
            full_name: string;
            role: components["schemas"]["Role"];
        };
        /** CurriculumCourseProgress */
        CurriculumCourseProgress: {
            /** Course Id */
            course_id: string;
            /** Course Code */
            course_code: string;
            /** Course Name */
            course_name: string;
            /** Credits */
            credits: number;
            /** Is Required */
            is_required: boolean;
            /** Course Group */
            course_group: string;
            /** Recommended Semester */
            recommended_semester: number;
            /** Completed */
            completed: boolean;
        };
        /** CurriculumCourseResponse */
        CurriculumCourseResponse: {
            /** Curriculum Id */
            curriculum_id: string;
            /** Course Id */
            course_id: string;
            /** Recommended Semester */
            recommended_semester: number;
            /** Is Required */
            is_required: boolean;
            /** Course Group */
            course_group: string;
        };
        /** CurriculumListResponse */
        CurriculumListResponse: {
            /** Items */
            items: components["schemas"]["CurriculumResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** CurriculumProgress */
        CurriculumProgress: {
            curriculum: components["schemas"]["LearningProgress"];
            /** Courses */
            courses: components["schemas"]["CurriculumCourseProgress"][];
        };
        /** CurriculumResponse */
        CurriculumResponse: {
            /** Id */
            id: string;
            /** Code */
            code: string;
            /** Name */
            name: string;
            /** Version No */
            version_no: number;
            /** Total Credits */
            total_credits: number;
            status: components["schemas"]["CurriculumStatus"];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * CurriculumStatus
         * @enum {string}
         */
        CurriculumStatus: "DRAFT" | "ACTIVE" | "ARCHIVED";
        /** EnrollmentListResponse */
        EnrollmentListResponse: {
            /** Items */
            items: components["schemas"]["EnrollmentResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** EnrollmentResponse */
        EnrollmentResponse: {
            /** Id */
            id: string;
            /** Student Id */
            student_id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Registration Period Id */
            registration_period_id: string;
            status: components["schemas"]["EnrollmentStatus"];
            /**
             * Registered At
             * Format: date-time
             */
            registered_at: string;
            /** Cancelled At */
            cancelled_at: string | null;
            /** Final Score */
            final_score: string | null;
            /** Letter Grade */
            letter_grade: string | null;
            result: components["schemas"]["CourseResult"] | null;
            /** Class Code */
            class_code?: string | null;
            /** Course Id */
            course_id?: string | null;
            /** Course Code */
            course_code?: string | null;
            /** Course Name */
            course_name?: string | null;
            /** Credits */
            credits?: number | null;
            /** Semester Id */
            semester_id?: string | null;
            /** Lecturers */
            lecturers?: {
                [key: string]: string;
            }[] | null;
        };
        /**
         * EnrollmentStatus
         * @enum {string}
         */
        EnrollmentStatus: "REGISTERED" | "CANCELLED" | "COMPLETED";
        /** EnrollmentSummary */
        EnrollmentSummary: {
            /** Total */
            total: number;
            /** Registered */
            registered: number;
            /** Completed */
            completed: number;
            /** Cancelled */
            cancelled: number;
        };
        /** ExamScheduleListResponse */
        ExamScheduleListResponse: {
            /** Items */
            items: components["schemas"]["ExamScheduleResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** ExamScheduleResponse */
        ExamScheduleResponse: {
            /** Id */
            id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Room Id */
            room_id: string;
            /** Start Period No */
            start_period_no: number;
            /** End Period No */
            end_period_no: number;
            type: components["schemas"]["ExamType"];
            /**
             * Exam Date
             * Format: date
             */
            exam_date: string;
            status: components["schemas"]["ExamScheduleStatus"];
        };
        /**
         * ExamScheduleStatus
         * @enum {string}
         */
        ExamScheduleStatus: "SCHEDULED" | "COMPLETED" | "CANCELLED";
        /**
         * ExamType
         * @enum {string}
         */
        ExamType: "MIDTERM" | "FINAL" | "OTHER";
        /** ForgotPasswordBody */
        ForgotPasswordBody: {
            /**
             * Email
             * Format: email
             */
            email: string;
        };
        /** GradeComponentListResponse */
        GradeComponentListResponse: {
            /** Items */
            items: components["schemas"]["GradeComponentResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** GradeComponentResponse */
        GradeComponentResponse: {
            /** Id */
            id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Name */
            name: string;
            /** Weight */
            weight: string;
            /** Max Score */
            max_score: string;
            /** Display Order */
            display_order: number;
        };
        /** GradeComponentResult */
        GradeComponentResult: {
            /** Component Id */
            component_id: string;
            /** Name */
            name: string;
            /** Weight */
            weight: string;
            /** Max Score */
            max_score: string;
            /** Score */
            score: string | null;
        };
        /** GradeImportConfirmBody */
        GradeImportConfirmBody: {
            /** Confirm Token */
            confirm_token: string;
        };
        /** GradeListResponse */
        GradeListResponse: {
            /** Items */
            items: components["schemas"]["GradeResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** GradeResponse */
        GradeResponse: {
            /** Enrollment Id */
            enrollment_id: string;
            /** Grade Component Id */
            grade_component_id: string;
            /** Score */
            score: string;
            /** Updated By */
            updated_by: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * GradingStatus
         * @enum {string}
         */
        GradingStatus: "DRAFT" | "FINALIZED";
        /** HTTPValidationError */
        HTTPValidationError: {
            /** Detail */
            detail?: components["schemas"]["ValidationError"][];
        };
        /** InboxNotificationResponse */
        InboxNotificationResponse: {
            /** Id */
            id: string;
            /** Sender Id */
            sender_id: string;
            /** Course Class Id */
            course_class_id: string | null;
            type: components["schemas"]["NotificationType"];
            /** Title */
            title: string;
            /** Content */
            content: string;
            status: components["schemas"]["NotificationStatus"];
            /** Published At */
            published_at: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
            /** Read At */
            read_at: string | null;
        };
        /** InboxPage */
        InboxPage: {
            /** Items */
            items: components["schemas"]["InboxNotificationResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** IssuedRecoveryLink */
        IssuedRecoveryLink: {
            request: components["schemas"]["RecoveryTicketResponse"];
            /** Reset Url */
            reset_url: string;
        };
        /** LearningProgress */
        LearningProgress: {
            /** Curriculum Id */
            curriculum_id: string;
            /** Name */
            name: string;
            /** Total Credits */
            total_credits: number;
            /** Earned Credits */
            earned_credits: number;
            /** Remaining Credits */
            remaining_credits: number;
            /** Completion Percentage */
            completion_percentage: number;
            /** Required Credits */
            required_credits: number;
            /** Required Completed Credits */
            required_completed_credits: number;
            /** Elective Completed Credits */
            elective_completed_credits: number;
        };
        /** LecturerProfileListResponse */
        LecturerProfileListResponse: {
            /** Items */
            items: components["schemas"]["LecturerProfileResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** LecturerProfileResponse */
        LecturerProfileResponse: {
            /** User Id */
            user_id: string;
            /** Lecturer Code */
            lecturer_code: string;
            /** Academic Title */
            academic_title: string;
            lecturer_status: components["schemas"]["LecturerStatus"];
        };
        /**
         * LecturerStatus
         * @enum {string}
         */
        LecturerStatus: "ACTIVE" | "INACTIVE";
        /** LessonPeriodListResponse */
        LessonPeriodListResponse: {
            /** Items */
            items: components["schemas"]["LessonPeriodResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** LessonPeriodResponse */
        LessonPeriodResponse: {
            /** Period No */
            period_no: number;
            /** Name */
            name: string;
            /**
             * Start Time
             * Format: time
             */
            start_time: string;
            /**
             * End Time
             * Format: time
             */
            end_time: string;
        };
        /** LoginBody */
        LoginBody: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /**
             * Password
             * Format: password
             */
            password: string;
        };
        /** LoginResponse */
        LoginResponse: {
            /** Expires In */
            expires_in: number;
        };
        /** NotificationPage */
        NotificationPage: {
            /** Items */
            items: components["schemas"]["NotificationResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** NotificationResponse */
        NotificationResponse: {
            /** Id */
            id: string;
            /** Sender Id */
            sender_id: string;
            /** Course Class Id */
            course_class_id: string | null;
            type: components["schemas"]["NotificationType"];
            /** Title */
            title: string;
            /** Content */
            content: string;
            status: components["schemas"]["NotificationStatus"];
            /** Published At */
            published_at: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * NotificationStatus
         * @enum {string}
         */
        NotificationStatus: "DRAFT" | "PUBLISHED" | "ARCHIVED";
        /**
         * NotificationType
         * @enum {string}
         */
        NotificationType: "CLASS" | "ACADEMIC" | "GENERAL";
        /** PublishNotificationBody */
        PublishNotificationBody: {
            /** Recipient Ids */
            recipient_ids?: string[] | null;
        };
        /** PublishedResult */
        PublishedResult: {
            /** Id */
            id: string;
            /** Student Id */
            student_id: string;
            /** Course Class Id */
            course_class_id: string;
            /** Registration Period Id */
            registration_period_id: string;
            status: components["schemas"]["EnrollmentStatus"];
            /**
             * Registered At
             * Format: date-time
             */
            registered_at: string;
            /** Cancelled At */
            cancelled_at: string | null;
            /** Final Score */
            final_score: string | null;
            /** Letter Grade */
            letter_grade: string | null;
            result: components["schemas"]["CourseResult"] | null;
            /** Class Code */
            class_code?: string | null;
            /** Course Id */
            course_id?: string | null;
            /** Course Code */
            course_code?: string | null;
            /** Course Name */
            course_name?: string | null;
            /** Credits */
            credits?: number | null;
            /** Semester Id */
            semester_id?: string | null;
            /** Lecturers */
            lecturers?: {
                [key: string]: string;
            }[] | null;
            /** Components */
            components: components["schemas"]["GradeComponentResult"][];
        };
        /** RecoveryTicketPage */
        RecoveryTicketPage: {
            /** Items */
            items: components["schemas"]["RecoveryTicketResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** RecoveryTicketResponse */
        RecoveryTicketResponse: {
            /** Id */
            id: string;
            /** User Id */
            user_id: string;
            /** Email */
            email: string;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Status */
            status: string;
            /** Handled By */
            handled_by: string | null;
            /** Handled At */
            handled_at: string | null;
            /** Expires At */
            expires_at: string | null;
            /** Sent By */
            sent_by: string | null;
            /** Sent At */
            sent_at: string | null;
            /** Completed At */
            completed_at: string | null;
        };
        /** RegistrationPeriodListResponse */
        RegistrationPeriodListResponse: {
            /** Items */
            items: components["schemas"]["RegistrationPeriodResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** RegistrationPeriodResponse */
        RegistrationPeriodResponse: {
            /** Id */
            id: string;
            /** Semester Id */
            semester_id: string;
            /** Name */
            name: string;
            /**
             * Start At
             * Format: date-time
             */
            start_at: string;
            /**
             * End At
             * Format: date-time
             */
            end_at: string;
            /**
             * Cancel Until
             * Format: date-time
             */
            cancel_until: string;
            /** Max Credits */
            max_credits: number;
            status: components["schemas"]["RegistrationPeriodStatus"];
        };
        /**
         * RegistrationPeriodStatus
         * @enum {string}
         */
        RegistrationPeriodStatus: "SCHEDULED" | "OPEN" | "CLOSED";
        /** ResetUserPasswordBody */
        ResetUserPasswordBody: {
            /**
             * New Password
             * Format: password
             */
            new_password: string;
        };
        /**
         * Role
         * @enum {string}
         */
        Role: "ADMIN" | "STUDENT" | "LECTURER" | "ACADEMIC_AFFAIRS";
        /** RoomListResponse */
        RoomListResponse: {
            /** Items */
            items: components["schemas"]["RoomResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** RoomResponse */
        RoomResponse: {
            /** Id */
            id: string;
            /** Code */
            code: string;
            /** Building */
            building: string;
            /** Capacity */
            capacity: number;
            status: components["schemas"]["RoomStatus"];
        };
        /**
         * RoomStatus
         * @enum {string}
         */
        RoomStatus: "AVAILABLE" | "UNAVAILABLE";
        /** SemesterListResponse */
        SemesterListResponse: {
            /** Items */
            items: components["schemas"]["SemesterResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** SemesterResponse */
        SemesterResponse: {
            /** Id */
            id: string;
            /** Academic Year Id */
            academic_year_id: string;
            /** Semester No */
            semester_no: number;
            /** Name */
            name: string;
            /**
             * Start Date
             * Format: date
             */
            start_date: string;
            /**
             * End Date
             * Format: date
             */
            end_date: string;
            status: components["schemas"]["SemesterStatus"];
        };
        /**
         * SemesterStatus
         * @enum {string}
         */
        SemesterStatus: "PLANNED" | "ACTIVE" | "CLOSED";
        /** StudentProfileListResponse */
        StudentProfileListResponse: {
            /** Items */
            items: components["schemas"]["StudentProfileResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** StudentProfileResponse */
        StudentProfileResponse: {
            /** User Id */
            user_id: string;
            /** Curriculum Id */
            curriculum_id: string;
            /** Student Code */
            student_code: string;
            /**
             * Enrollment Date
             * Format: date
             */
            enrollment_date: string;
            student_status: components["schemas"]["StudentStatus"];
        };
        /** StudentRegistrationBody */
        StudentRegistrationBody: {
            /**
             * Course Class Id
             * Format: uuid
             */
            course_class_id: string;
            /**
             * Registration Period Id
             * Format: uuid
             */
            registration_period_id: string;
        };
        /**
         * StudentStatus
         * @enum {string}
         */
        StudentStatus: "ACTIVE" | "SUSPENDED" | "GRADUATED" | "DROPPED";
        /** TeachingAssignmentListResponse */
        TeachingAssignmentListResponse: {
            /** Items */
            items: components["schemas"]["TeachingAssignmentResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** TeachingAssignmentResponse */
        TeachingAssignmentResponse: {
            /** Course Class Id */
            course_class_id: string;
            /** Lecturer Id */
            lecturer_id: string;
            /**
             * Assigned At
             * Format: date-time
             */
            assigned_at: string;
        };
        /** UpdateAcademicYearBody */
        UpdateAcademicYearBody: {
            /** Code */
            code?: string | null;
            /** Start Year */
            start_year?: number | null;
            /** End Year */
            end_year?: number | null;
            /** Start Date */
            start_date?: string | null;
            /** End Date */
            end_date?: string | null;
            status?: components["schemas"]["AcademicYearStatus"] | null;
        };
        /** UpdateAttendanceBody */
        UpdateAttendanceBody: {
            status?: components["schemas"]["AttendanceStatus"] | null;
            /** Note */
            note?: string | null;
        };
        /** UpdateClassScheduleBody */
        UpdateClassScheduleBody: {
            /** Course Class Id */
            course_class_id?: string | null;
            /** Room Id */
            room_id?: string | null;
            /** Day Of Week */
            day_of_week?: number | null;
            /** Start Period No */
            start_period_no?: number | null;
            /** End Period No */
            end_period_no?: number | null;
            /** Start Date */
            start_date?: string | null;
            /** End Date */
            end_date?: string | null;
        };
        /** UpdateClassSessionBody */
        UpdateClassSessionBody: {
            /** Course Class Id */
            course_class_id?: string | null;
            /** Class Schedule Id */
            class_schedule_id?: string | null;
            /** Lecturer Id */
            lecturer_id?: string | null;
            /** Room Id */
            room_id?: string | null;
            /** Start Period No */
            start_period_no?: number | null;
            /** End Period No */
            end_period_no?: number | null;
            /** Session Date */
            session_date?: string | null;
            /** Topic */
            topic?: string | null;
            status?: components["schemas"]["ClassSessionStatus"] | null;
        };
        /** UpdateCourseBody */
        UpdateCourseBody: {
            /** Code */
            code?: string | null;
            /** Name */
            name?: string | null;
            /** Credits */
            credits?: number | null;
            /** Description */
            description?: string | null;
            status?: components["schemas"]["CourseStatus"] | null;
        };
        /** UpdateCourseClassBody */
        UpdateCourseClassBody: {
            /** Course Id */
            course_id?: string | null;
            /** Semester Id */
            semester_id?: string | null;
            /** Class Code */
            class_code?: string | null;
            /** Capacity */
            capacity?: number | null;
            status?: components["schemas"]["CourseClassStatus"] | null;
        };
        /** UpdateCoursePrerequisiteBody */
        UpdateCoursePrerequisiteBody: {
            /** Minimum Grade */
            minimum_grade: string;
        };
        /** UpdateCurriculumBody */
        UpdateCurriculumBody: {
            /** Code */
            code?: string | null;
            /** Name */
            name?: string | null;
            status?: components["schemas"]["CurriculumStatus"] | null;
        };
        /** UpdateCurriculumCourseBody */
        UpdateCurriculumCourseBody: {
            /** Recommended Semester */
            recommended_semester: number;
            /** Is Required */
            is_required: boolean;
            /**
             * Course Group
             * @default
             */
            course_group: string;
        };
        /** UpdateEnrollmentBody */
        UpdateEnrollmentBody: {
            /** Registration Period Id */
            registration_period_id?: string | null;
        };
        /** UpdateExamScheduleBody */
        UpdateExamScheduleBody: {
            /** Course Class Id */
            course_class_id?: string | null;
            /** Room Id */
            room_id?: string | null;
            /** Start Period No */
            start_period_no?: number | null;
            /** End Period No */
            end_period_no?: number | null;
            type?: components["schemas"]["ExamType"] | null;
            /** Exam Date */
            exam_date?: string | null;
            status?: components["schemas"]["ExamScheduleStatus"] | null;
        };
        /** UpdateGradeBody */
        UpdateGradeBody: {
            /** Score */
            score?: number | string | null;
        };
        /** UpdateGradeComponentBody */
        UpdateGradeComponentBody: {
            /** Name */
            name?: string | null;
            /** Weight */
            weight?: number | string | null;
            /** Max Score */
            max_score?: number | string | null;
            /** Display Order */
            display_order?: number | null;
        };
        /** UpdateLecturerProfileBody */
        UpdateLecturerProfileBody: {
            /** Lecturer Code */
            lecturer_code?: string | null;
            /** Academic Title */
            academic_title?: string | null;
            lecturer_status?: components["schemas"]["LecturerStatus"] | null;
        };
        /** UpdateLessonPeriodBody */
        UpdateLessonPeriodBody: {
            /** Name */
            name?: string | null;
            /** Start Time */
            start_time?: string | null;
            /** End Time */
            end_time?: string | null;
        };
        /** UpdateNotificationBody */
        UpdateNotificationBody: {
            /** Title */
            title?: string | null;
            /** Content */
            content?: string | null;
        };
        /** UpdateRegistrationPeriodBody */
        UpdateRegistrationPeriodBody: {
            /** Semester Id */
            semester_id?: string | null;
            /** Name */
            name?: string | null;
            /** Start At */
            start_at?: string | null;
            /** End At */
            end_at?: string | null;
            /** Cancel Until */
            cancel_until?: string | null;
            /** Max Credits */
            max_credits?: number | null;
        };
        /** UpdateRoomBody */
        UpdateRoomBody: {
            /** Code */
            code?: string | null;
            /** Building */
            building?: string | null;
            /** Capacity */
            capacity?: number | null;
            status?: components["schemas"]["RoomStatus"] | null;
        };
        /** UpdateSemesterBody */
        UpdateSemesterBody: {
            /** Semester No */
            semester_no?: number | null;
            /** Name */
            name?: string | null;
            /** Start Date */
            start_date?: string | null;
            /** End Date */
            end_date?: string | null;
            status?: components["schemas"]["SemesterStatus"] | null;
        };
        /** UpdateStudentProfileBody */
        UpdateStudentProfileBody: {
            /** Curriculum Id */
            curriculum_id?: string | null;
            /** Student Code */
            student_code?: string | null;
            /** Enrollment Date */
            enrollment_date?: string | null;
            student_status?: components["schemas"]["StudentStatus"] | null;
        };
        /** UpdateUserBody */
        UpdateUserBody: {
            /** Full Name */
            full_name?: string | null;
            /** Email */
            email?: string | null;
            role?: components["schemas"]["Role"] | null;
            status?: components["schemas"]["UserStatus"] | null;
        };
        /** UserListResponse */
        UserListResponse: {
            /** Items */
            items: components["schemas"]["UserResponse"][];
            /** Page */
            page: number;
            /** Limit */
            limit: number;
            /** Total */
            total: number;
        };
        /** UserResponse */
        UserResponse: {
            /** Id */
            id: string;
            role: components["schemas"]["Role"];
            /** Email */
            email: string;
            /** Full Name */
            full_name: string;
            status: components["schemas"]["UserStatus"];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /**
         * UserStatus
         * @enum {string}
         */
        UserStatus: "ACTIVE" | "LOCKED" | "DISABLED";
        /** ValidationError */
        ValidationError: {
            /** Location */
            loc: (string | number)[];
            /** Message */
            msg: string;
            /** Error Type */
            type: string;
            /** Input */
            input?: unknown;
            /** Context */
            ctx?: Record<string, never>;
        };
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    login_auth_login_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["LoginBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LoginResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    me_auth_me_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserResponse"];
                };
            };
        };
    };
    list_users_auth_users_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                search?: string | null;
                status?: components["schemas"]["UserStatus"] | null;
                role?: components["schemas"]["Role"] | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_user_auth_users_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateUserBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_user_auth_users__user_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_user_auth_users__user_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateUserBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    reset_user_password_auth_users__user_id__password_put: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ResetUserPasswordBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    logout_auth_logout_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    change_password_auth_change_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ChangePasswordBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    forgot_password_auth_forgot_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ForgotPasswordBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            202: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    complete_recovery_auth_reset_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CompleteRecoveryBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_recovery_requests_auth_password_recovery_requests_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                status?: ("PENDING" | "ISSUED" | "EXPIRED" | "REJECTED" | "COMPLETED") | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecoveryTicketPage"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    approve_recovery_auth_password_recovery_requests__request_id__approve_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                request_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["IssuedRecoveryLink"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    reject_recovery_auth_password_recovery_requests__request_id__reject_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                request_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    mark_recovery_sent_auth_password_recovery_requests__request_id__mark_sent_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                request_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_curriculums_curriculums_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                status?: components["schemas"]["CurriculumStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_curriculum_curriculums_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateCurriculumBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_curriculum_curriculums__curriculum_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_curriculum_curriculums__curriculum_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_curriculum_curriculums__curriculum_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCurriculumBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_curriculum_courses_curriculums__curriculum_id__courses_get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumCourseResponse"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    add_curriculum_course_curriculums__curriculum_id__courses_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AddCurriculumCourseBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumCourseResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_curriculum_course_curriculums__curriculum_id__courses__course_id__put: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
                course_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCurriculumCourseBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumCourseResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    remove_curriculum_course_curriculums__curriculum_id__courses__course_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                curriculum_id: string;
                course_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_academic_years_academic_years_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                status?: components["schemas"]["AcademicYearStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AcademicYearListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_academic_year_academic_years_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateAcademicYearBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AcademicYearResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_academic_year_academic_years__year_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                year_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AcademicYearResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_academic_year_academic_years__year_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                year_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_academic_year_academic_years__year_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                year_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateAcademicYearBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AcademicYearResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_semesters_semesters_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                academic_year_id?: string | null;
                status?: components["schemas"]["SemesterStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SemesterListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_semester_semesters_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateSemesterBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SemesterResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_semester_semesters__semester_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                semester_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SemesterResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_semester_semesters__semester_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                semester_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_semester_semesters__semester_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                semester_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateSemesterBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SemesterResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_courses_courses_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                status?: components["schemas"]["CourseStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_course_courses_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateCourseBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_course_courses__course_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_course_courses__course_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_course_courses__course_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCourseBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_course_prerequisites_courses__course_id__prerequisites_get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CoursePrerequisiteResponse"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    add_course_prerequisite_courses__course_id__prerequisites_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AddCoursePrerequisiteBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CoursePrerequisiteResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    remove_course_prerequisite_courses__course_id__prerequisites__prerequisite_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
                prerequisite_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_course_prerequisite_courses__course_id__prerequisites__prerequisite_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_id: string;
                prerequisite_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCoursePrerequisiteBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CoursePrerequisiteResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_students_students_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                search?: string | null;
                status?: components["schemas"]["StudentStatus"] | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["StudentProfileListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_student_students_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateStudentProfileBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["StudentProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_student_students__user_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["StudentProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_student_students__user_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_student_students__user_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateStudentProfileBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["StudentProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_lecturers_lecturers_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                search?: string | null;
                status?: components["schemas"]["LecturerStatus"] | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LecturerProfileListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_lecturer_lecturers_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateLecturerProfileBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LecturerProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_lecturer_lecturers__user_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LecturerProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_lecturer_lecturers__user_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_lecturer_lecturers__user_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                user_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateLecturerProfileBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LecturerProfileResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_room_rooms_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                status?: components["schemas"]["RoomStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RoomListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_room_rooms_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateRoomBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RoomResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_room_rooms__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RoomResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_room_rooms__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_room_rooms__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateRoomBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RoomResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_course_class_course_classes_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_id?: string | null;
                semester_id?: string | null;
                status?: components["schemas"]["CourseClassStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseClassListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_course_class_course_classes_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateCourseClassBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseClassResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_course_class_course_classes__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseClassResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_course_class_course_classes__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_course_class_course_classes__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateCourseClassBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseClassResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_teaching_assignment_teaching_assignments_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
                lecturer_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeachingAssignmentListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_teaching_assignment_teaching_assignments_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateTeachingAssignmentBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeachingAssignmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_teaching_assignment_teaching_assignments__course_class_id___lecturer_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
                lecturer_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TeachingAssignmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_teaching_assignment_teaching_assignments__course_class_id___lecturer_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
                lecturer_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_lesson_period_lesson_periods_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonPeriodListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_lesson_period_lesson_periods_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateLessonPeriodBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_lesson_period_lesson_periods__period_no__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                period_no: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_lesson_period_lesson_periods__period_no__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                period_no: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_lesson_period_lesson_periods__period_no__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                period_no: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateLessonPeriodBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_class_schedule_class_schedules_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassScheduleListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_class_schedule_class_schedules_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateClassScheduleBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_class_schedule_class_schedules__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_class_schedule_class_schedules__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_class_schedule_class_schedules__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateClassScheduleBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_class_session_class_sessions_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassSessionListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_class_session_class_sessions_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateClassSessionBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassSessionResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_class_session_class_sessions__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassSessionResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_class_session_class_sessions__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_class_session_class_sessions__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateClassSessionBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassSessionResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_exam_schedule_exam_schedules_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExamScheduleListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_exam_schedule_exam_schedules_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateExamScheduleBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExamScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_exam_schedule_exam_schedules__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExamScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_exam_schedule_exam_schedules__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_exam_schedule_exam_schedules__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateExamScheduleBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExamScheduleResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_registration_period_registration_periods_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                semester_id?: string | null;
                status?: components["schemas"]["RegistrationPeriodStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_registration_period_registration_periods_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateRegistrationPeriodBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_registration_period_registration_periods__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_registration_period_registration_periods__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_registration_period_registration_periods__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateRegistrationPeriodBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    open_registration_period_registration_periods__id__open_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    close_registration_period_registration_periods__id__close_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegistrationPeriodResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_enrollment_enrollments_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
                status?: components["schemas"]["EnrollmentStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_enrollment_enrollments_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateEnrollmentBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_enrollment_enrollments__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_enrollment_enrollments__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_enrollment_enrollments__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateEnrollmentBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_my_enrollments_my_enrollments_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                semester_id?: string | null;
                status?: components["schemas"]["EnrollmentStatus"] | null;
                search?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    register_course_class_my_enrollments_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["StudentRegistrationBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    enrollment_detail_my_enrollments__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    cancel_course_registration_my_enrollments__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_attendance_attendance_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                class_session_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AttendanceListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_attendance_attendance_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateAttendanceBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AttendanceResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_attendance_attendance__class_session_id___enrollment_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                class_session_id: string;
                enrollment_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AttendanceResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_attendance_attendance__class_session_id___enrollment_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                class_session_id: string;
                enrollment_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateAttendanceBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AttendanceResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_grade_component_grade_components_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeComponentListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_grade_component_grade_components_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateGradeComponentBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeComponentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_grade_component_grade_components__id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeComponentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_grade_component_grade_components__id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_grade_component_grade_components__id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateGradeComponentBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeComponentResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    finalize_grades_grades_classes__course_class_id__finalize_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CourseClassResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_grade_grades_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                course_class_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeListResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_grade_grades_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateGradeBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_grade_grades__enrollment_id___grade_component_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                enrollment_id: string;
                grade_component_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_grade_grades__enrollment_id___grade_component_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                enrollment_id: string;
                grade_component_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_grade_grades__enrollment_id___grade_component_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                enrollment_id: string;
                grade_component_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateGradeBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GradeResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    grade_import_template_grades_classes__course_class_id__import_template_get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    grade_import_preview_grades_classes__course_class_id__import_preview_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "multipart/form-data": components["schemas"]["Body_grade_import_preview_grades_classes__course_class_id__import_preview_post"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    grade_import_confirm_grades_classes__course_class_id__import_confirm_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["GradeImportConfirmBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_notification_notifications_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateNotificationBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["NotificationResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list_inbox_notifications_inbox_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                unread_only?: boolean;
                search?: string | null;
                type?: components["schemas"]["NotificationType"] | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["InboxPage"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    notification_unread_count_notifications_unread_count_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: number;
                    };
                };
            };
        };
    };
    list_sent_notifications_sent_get: {
        parameters: {
            query?: {
                page?: number;
                limit?: number;
                search?: string | null;
                status?: components["schemas"]["NotificationStatus"] | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["NotificationPage"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    notification_detail_notifications__notification_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                notification_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["InboxNotificationResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    archive_notification_notifications__notification_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                notification_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_notification_notifications__notification_id__patch: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                notification_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateNotificationBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["NotificationResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    publish_notification_notifications__notification_id__publish_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                notification_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PublishNotificationBody"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["NotificationResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    mark_notification_read_notifications__notification_id__read_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                notification_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["InboxNotificationResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    enrollment_summary_my_enrollments_summary_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EnrollmentSummary"];
                };
            };
        };
    };
    my_results_my_results_get: {
        parameters: {
            query?: {
                semester_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PublishedResult"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    my_result_my_results__course_class_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PublishedResult"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    my_academic_summary_my_academic_summary_get: {
        parameters: {
            query?: {
                semester_id?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AcademicSummary"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    my_learning_progress_my_learning_progress_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LearningProgress"];
                };
            };
        };
    };
    my_progress_courses_my_learning_progress_courses_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumCourseProgress"][];
                };
            };
        };
    };
    my_progress_curriculum_my_learning_progress_curriculum_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CurriculumProgress"];
                };
            };
        };
    };
    my_class_schedule_my_schedules_classes_get: {
        parameters: {
            query?: {
                from_date?: string | null;
                to_date?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CalendarEvent"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    my_exam_schedule_my_schedules_exams_get: {
        parameters: {
            query?: {
                from_date?: string | null;
                to_date?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CalendarEvent"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    my_teaching_schedule_my_schedules_teaching_get: {
        parameters: {
            query?: {
                from_date?: string | null;
                to_date?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CalendarEvent"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_class_roster_course_classes__course_class_id__students_get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClassRosterStudent"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    export_class_roster_course_classes__course_class_id__students_export_get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                course_class_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
}
