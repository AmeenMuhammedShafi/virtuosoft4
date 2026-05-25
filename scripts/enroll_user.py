# scripts/enroll_user.py

import cv2

from recognition.enrollment_manager import (
    EnrollmentManager
)


# =========================================================
# DRAW TEXT
# =========================================================

def draw_text(

    frame,

    text,

    y,

    color=(0, 255, 0),

    scale=0.8
):

    cv2.putText(

        frame,

        text,

        (30, y),

        cv2.FONT_HERSHEY_SIMPLEX,

        scale,

        color,

        2
    )


# =========================================================
# MAIN
# =========================================================

def main():

    # =====================================================
    # USER INPUT
    # =====================================================

    employee_id = input(
        "Employee ID: "
    )

    employee_name = input(
        "Employee Name: "
    )

    # =====================================================
    # MANAGER
    # =====================================================

    manager = EnrollmentManager()

    # =====================================================
    # CAMERA
    # =====================================================

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():

        print(
            "[ERROR] camera open failed"
        )

        return

    print(
        "\n[INFO] Press SPACE to capture"
    )

    print(
        "[INFO] Press Q to quit\n"
    )

    pose_embeddings = {}

    pose_index = 0

    required_poses = \
        manager.required_poses

    # =====================================================
    # LOOP
    # =====================================================

    while True:

        success, frame = cap.read()

        if not success:

            print(
                "[ERROR] frame read failed"
            )

            break

        current_pose = \
            required_poses[pose_index]

        instruction = \
            manager.get_pose_instruction(
                current_pose
            )

        # =================================================
        # FACE VALIDATION
        # =================================================

        face_result = \
            manager.face_detector.detect_primary_face(
                frame
            )

        valid, message = \
            manager.validate_face(
                face_result
            )

        # =================================================
        # DRAW FACE BOX
        # =================================================

        if face_result.detected:

            x1, y1, x2, y2 = \
                face_result.bbox

            color = (
                (0, 255, 0)
                if valid
                else
                (0, 0, 255)
            )

            cv2.rectangle(

                frame,

                (x1, y1),

                (x2, y2),

                color,

                2
            )

        # =================================================
        # OVERLAYS
        # =================================================

        draw_text(

            frame,

            f"Pose: {current_pose.upper()}",

            40
        )

        draw_text(

            frame,

            instruction,

            80,

            (0, 255, 255)
        )

        draw_text(

            frame,

            f"Status: {message}",

            120,

            (
                (0, 255, 0)
                if valid
                else
                (0, 0, 255)
            )
        )

        draw_text(

            frame,

            f"Captured: "
            f"{len(pose_embeddings)}/"
            f"{len(required_poses)}",

            160
        )

        draw_text(

            frame,

            "SPACE = Capture",

            220,

            (255, 255, 255),

            0.7
        )

        draw_text(

            frame,

            "Q = Quit",

            260,

            (255, 255, 255),

            0.7
        )

        # =================================================
        # SHOW
        # =================================================

        cv2.imshow(
            "Enrollment",
            frame
        )

        key = cv2.waitKey(1)

        # =================================================
        # QUIT
        # =================================================

        if key == ord("q"):

            break

        # =================================================
        # CAPTURE
        # =================================================

        if key == ord(" "):

            if not valid:

                print(
                    f"[FAILED] {message}"
                )

                continue

            success, message, embedding = \
                manager.capture_embedding(
                    frame
                )

            if not success:

                print(
                    f"[FAILED] {message}"
                )

                continue

            pose_embeddings[
                current_pose
            ] = embedding

            print(
                f"[CAPTURED] "
                f"{current_pose}"
            )

            pose_index += 1

            # =============================================
            # FINISHED
            # =============================================

            if (
                pose_index >=
                len(required_poses)
            ):

                break

    # =====================================================
    # SAVE
    # =====================================================

    if (
        len(pose_embeddings) ==
        len(required_poses)
    ):

        save_path = \
            manager.save_enrollment(

                employee_id=
                    employee_id,

                employee_name=
                    employee_name,

                pose_embeddings=
                    pose_embeddings
            )

        print(
            "\n[SUCCESS] "
            "Enrollment completed"
        )

        print(
            f"Saved to: "
            f"{save_path}"
        )

    else:

        print(
            "\n[FAILED] "
            "Enrollment incomplete"
        )

    # =====================================================
    # CLEANUP
    # =====================================================

    cap.release()

    cv2.destroyAllWindows()


# =========================================================
# ENTRYPOINT
# =========================================================

if __name__ == "__main__":

    main()