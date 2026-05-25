# tracking/association.py

import numpy as np


# =========================================================
# IOU
# =========================================================

def compute_iou(
    box_a,
    box_b
):

    ax1, ay1, ax2, ay2 = box_a

    bx1, by1, bx2, by2 = box_b

    # =====================================================
    # INTERSECTION
    # =====================================================

    inter_x1 = max(ax1, bx1)

    inter_y1 = max(ay1, by1)

    inter_x2 = min(ax2, bx2)

    inter_y2 = min(ay2, by2)

    inter_width = max(
        0,
        inter_x2 - inter_x1
    )

    inter_height = max(
        0,
        inter_y2 - inter_y1
    )

    intersection = (
        inter_width *
        inter_height
    )

    # =====================================================
    # AREA
    # =====================================================

    area_a = (
        (ax2 - ax1) *
        (ay2 - ay1)
    )

    area_b = (
        (bx2 - bx1) *
        (by2 - by1)
    )

    union = (
        area_a +
        area_b -
        intersection
    )

    if union <= 0:
        return 0.0

    iou = intersection / union

    return float(iou)


# =========================================================
# BEST MATCH
# =========================================================

def find_best_match(
    target_box,
    candidate_boxes,
    iou_threshold=0.3
):

    best_iou = 0.0

    best_index = -1

    for index, candidate_box in \
            enumerate(candidate_boxes):

        iou = compute_iou(
            target_box,
            candidate_box
        )

        if iou > best_iou:

            best_iou = iou

            best_index = index

    if best_iou < iou_threshold:

        return -1, 0.0

    return best_index, best_iou


# =========================================================
# CENTER DISTANCE
# =========================================================

def center_distance(
    box_a,
    box_b
):

    ax1, ay1, ax2, ay2 = box_a

    bx1, by1, bx2, by2 = box_b

    center_a_x = (ax1 + ax2) / 2
    center_a_y = (ay1 + ay2) / 2

    center_b_x = (bx1 + bx2) / 2
    center_b_y = (by1 + by2) / 2

    distance = np.sqrt(

        (
            center_a_x - center_b_x
        ) ** 2 +

        (
            center_a_y - center_b_y
        ) ** 2
    )

    return float(distance)


# =========================================================
# FACE TO PERSON ASSOCIATION
# =========================================================

def associate_face_to_person(

    face_bbox,

    person_tracks
):

    best_track = None

    best_iou = 0.0

    for track in person_tracks:

        iou = compute_iou(

            face_bbox,

            track.bbox
        )

        if iou > best_iou:

            best_iou = iou

            best_track = track

    return best_track