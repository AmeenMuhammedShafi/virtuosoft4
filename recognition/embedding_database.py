# recognition/embedding_database.py

import os
import pickle

import numpy as np

from core.contracts import RecognitionResult


class EmbeddingDatabase:

    def __init__(
        self,
        embeddings_dir="storage/embeddings",
        similarity_threshold=0.50
    ):

        self.embeddings_dir = embeddings_dir

        self.similarity_threshold = similarity_threshold

        self.database = {}

        self.load_database()

    # =====================================================
    # LOAD DATABASE
    # =====================================================

    def load_database(self):

        self.database = {}

        if not os.path.exists(
            self.embeddings_dir
        ):

            import logging

            logging.warning(
                "[DATABASE] embeddings directory missing: %s",
                self.embeddings_dir,
            )

            return

        employee_dirs = os.listdir(
            self.embeddings_dir
        )

        for employee_id in employee_dirs:

            employee_path = os.path.join(
                self.embeddings_dir,
                employee_id
            )

            if not os.path.isdir(employee_path):
                continue

            embedding_file = os.path.join(
                employee_path,
                "embeddings.pkl"
            )

            if not os.path.exists(
                embedding_file
            ):

                continue

            try:

                with open(
                    embedding_file,
                    "rb"
                ) as f:

                    data = pickle.load(f)

                avg_embedding = np.array(
                    data["average_embedding"],
                    dtype=np.float32
                )

                avg_embedding = self.normalize(
                    avg_embedding
                )

                pose_embeddings = {}

                for pose_name, embedding in \
                        data["embeddings"].items():

                    emb = np.array(
                        embedding,
                        dtype=np.float32
                    )

                    pose_embeddings[
                        pose_name
                    ] = self.normalize(emb)

                self.database[employee_id] = {

                    "employee_id":
                        data["employee_id"],

                    "employee_name":
                        data["employee_name"],

                    "average_embedding":
                        avg_embedding,

                    "pose_embeddings":
                        pose_embeddings
                }

                import logging

                logging.info("[LOADED] %s", data["employee_name"])

            except Exception as e:

                import logging

                logging.exception(
                    "[DATABASE ERROR] %s: %s", employee_id, e
                )

        import logging

        logging.info("[DATABASE] total users = %d", len(self.database))

    # =====================================================
    # NORMALIZE EMBEDDING
    # =====================================================

    def normalize(self, embedding):

        norm = np.linalg.norm(embedding)

        if norm == 0:
            return embedding

        return embedding / norm

    # =====================================================
    # COSINE SIMILARITY
    # =====================================================

    def cosine_similarity(
        self,
        embedding1,
        embedding2
    ):

        similarity = np.dot(
            embedding1,
            embedding2
        )

        return float(similarity)

    # =====================================================
    # FIND BEST MATCH
    # =====================================================

    def find_best_match(
        self,
        query_embedding
    ):

        if len(self.database) == 0:

            return RecognitionResult(
                matched=False,
                confidence=0.0
            )

        query_embedding = self.normalize(
            np.array(
                query_embedding,
                dtype=np.float32
            )
        )

        best_score = -1.0

        best_identity = None

        # =================================================
        # SEARCH DATABASE
        # =================================================

        for _, employee_data in \
                self.database.items():

            highest_identity_score = -1.0

            # =============================================
            # AVERAGE EMBEDDING
            # =============================================

            avg_score = self.cosine_similarity(

                query_embedding,

                employee_data[
                    "average_embedding"
                ]
            )

            highest_identity_score = avg_score

            # =============================================
            # POSE EMBEDDINGS
            # =============================================

            for _, pose_embedding in \
                    employee_data[
                        "pose_embeddings"
                    ].items():

                score = self.cosine_similarity(
                    query_embedding,
                    pose_embedding
                )

                if score > highest_identity_score:

                    highest_identity_score = score

            # =============================================
            # GLOBAL BEST
            # =============================================

            if highest_identity_score > best_score:

                best_score = highest_identity_score

                best_identity = employee_data

        # =================================================
        # THRESHOLD DECISION
        # =================================================

        if (
            best_identity is not None
            and
            best_score >= self.similarity_threshold
        ):

            return RecognitionResult(

                matched=True,

                employee_id=
                    best_identity["employee_id"],

                employee_name=
                    best_identity["employee_name"],

                confidence=
                    round(best_score, 4)
            )

        return RecognitionResult(

            matched=False,

            confidence=round(best_score, 4)
        )