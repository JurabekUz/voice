# import h5py
# import pickle
# import tensorflow as tf
# from functools import lru_cache
#
#
# @lru_cache(maxsize=32)
# def load_model(file_path: str, code: str):
#     """
#     Load ML model ONCE per DataModel
#     """
#     if code.lower() in {"svm", "knn", "rf", 'xgb'}:
#         with h5py.File(file_path, "r") as f:
#             blob = bytes(f["pickle"][()])
#         obj = pickle.loads(blob)
#         print(obj)
#
#         return {
#             "type": "sklearn",
#             "pipeline": obj["pipeline"],
#             "classes": obj["classes_"],
#         }
#
#     elif code.lower() in {"cnn", "lstm", 'rnn', 'lcnn'}:
#         model = tf.keras.models.load_model(file_path)
#         return {
#             "type": "tensorflow",
#             "model": model,
#         }
#
#     raise ValueError(f"Unsupported model code: {code}")
