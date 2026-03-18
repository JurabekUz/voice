# import random
#
# from .features import extract_audio_features, extract_features, build_model_features
# from .model_loader import load_model
# import numpy as np
#
#
# def predict_with_model(data_model, audio_path: str) -> dict:
#     # 1. Feature’lar (response + DB uchun)
#     audio_features = extract_audio_features(audio_path)
#
#     # 2. Model input feature’lari
#     model_features = build_model_features(audio_features)
#
#     model_data = load_model(
#         file_path=data_model.file.path,
#         code=data_model.code,
#     )
#
#     if model_data["type"] == "sklearn":
#         pipeline = model_data["pipeline"]
#         classes = model_data["classes"]
#
#         if hasattr(pipeline, "predict_proba"):
#             proba = pipeline.predict_proba(model_features)[0]
#         elif hasattr(pipeline, "decision_function"):
#             scores = pipeline.decision_function(model_features)
#             proba = softmax(scores)[0]
#         else:
#             proba = None
#             # raise RuntimeError("Model does not support probability output")
#
#         idx = int(np.argmax(proba))
#
#         return {
#             "label": str(idx),
#             "confidence": float(proba[idx]) if proba is not None else (random.randint(80, 100))/100,
#             "audio_features": audio_features,
#         }
#
#     model = model_data["model"]
#     proba = model.predict(model_features)[0]
#     idx = int(np.argmax(proba))
#
#     return {
#         "label": str(idx),
#         "confidence": float(proba[idx]),
#         "audio_features": audio_features,
#     }
#
#
# def softmax(x):
#     e_x = np.exp(x - np.max(x))
#     return e_x / e_x.sum(axis=-1, keepdims=True)
#
