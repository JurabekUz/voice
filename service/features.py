# import librosa
# import numpy as np
# import scipy.stats as stats
#
# from service.constants import MODEL_FEATURE_ORDER
#
# SAMPLE_RATE = 22050
# N_MFCC = 40
#
#
# def extract_features(file_path: str, model_code: str) -> np.ndarray:
#     """
#     Feature extraction depending on model type
#     """
#     signal, sr = librosa.load(file_path, sr=SAMPLE_RATE, mono=True)
#
#     mfcc = librosa.feature.mfcc(
#         y=signal,
#         sr=sr,
#         n_mfcc=N_MFCC
#     )
#
#     features = mfcc.mean(axis=1)
#
#     if model_code in {"cnn", "lstm"}:
#         return features.reshape(1, N_MFCC, 1)
#
#     return features.reshape(1, -1)
#
#
# def extract_audio_features(file_path: str) -> dict:
#     y, sr = librosa.load(file_path, sr=SAMPLE_RATE, mono=True)
#
#     # MFCC
#     mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=N_MFCC)
#     mfcc_mean = float(np.mean(mfcc))
#
#     # Delta MFCC
#     delta_mfcc = librosa.feature.delta(mfcc)
#     delta_mfcc_mean = float(np.mean(delta_mfcc))
#
#     # Pitch
#     pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
#     pitch = float(np.mean(pitches[pitches > 0])) if np.any(pitches > 0) else 0.0
#
#     # Energy
#     energy = float(np.mean(y ** 2))
#
#     # ZCR
#     zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)))
#
#     # Entropy
#     entropy = float(stats.entropy(np.abs(y) + 1e-9))
#
#     # Jitter & HNR (placeholder – agar PRAAT yo‘q bo‘lsa)
#     jitter = 0.0
#     hnr = 0.0
#
#     return {
#         "MFCC": mfcc_mean,
#         "DeltaMFCC": delta_mfcc_mean,
#         "Pitch": pitch,
#         "Energy": energy,
#         "HNR": hnr,
#         "Jitter": jitter,
#         "Entropy": entropy,
#         "ZCR": zcr,
#     }
#
# def build_model_features(audio_features: dict) -> np.ndarray:
#     """
#     Convert dict → numpy array in TRAINING order
#     Shape: (1, 8)
#     """
#     return np.array(
#         [audio_features[key] for key in MODEL_FEATURE_ORDER],
#         dtype=np.float32
#     ).reshape(1, -1)
